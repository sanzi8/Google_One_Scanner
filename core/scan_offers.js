// scan_offers.js —— 只查询、不下单：单连接复用 + 并发分批流式查询所有 SKU 的 offer 与定价阶段
// Python 侧替换 PRODUCTS 占位行；发送格式：
//   {ev:"offer", product, title, id, token, tags, phases:[{micros, cur, period, cycles, free, fmt}]}
//   {ev:"progress", done, total, chunks_done, chunks_total}
//   {ev:"done"}
var MODULE_APK = "/data/local/tmp/module_521.apk";
var PRODUCTS = [];   // ← Python 注入
var CHUNK_SIZE = 18; // Play Billing 单次查询上限约 20 个 SKU
var CONCURRENCY = 6; // 单连接并发批次

Java.perform(function () {
    var context = Java.use("android.app.ActivityThread").currentApplication().getApplicationContext();
    var ArrayList = Java.use("java.util.ArrayList");
    var List = Java.use("java.util.List");

    var DexClassLoader = Java.use("dalvik.system.DexClassLoader");
    var dexLoader = DexClassLoader.$new(MODULE_APK,
        context.getCodeCacheDir().getAbsolutePath(), null, context.getClassLoader());
    Java.classFactory.loader = dexLoader;

    var BillingClient = Java.use("com.android.billingclient.api.BillingClient");
    var QueryProductDetailsParams = Java.use("com.android.billingclient.api.QueryProductDetailsParams");
    var QpdProduct = Java.use("com.android.billingclient.api.QueryProductDetailsParams$Product");
    var PurchasesUpdatedListener = Java.use("com.android.billingclient.api.PurchasesUpdatedListener");
    var BillingClientStateListener = Java.use("com.android.billingclient.api.BillingClientStateListener");
    var ProductDetailsResponseListener = Java.use("com.android.billingclient.api.ProductDetailsResponseListener");
    var ProductDetails = Java.use("com.android.billingclient.api.ProductDetails");
    var SOD = Java.use("com.android.billingclient.api.ProductDetails$SubscriptionOfferDetails");
    var PP = Java.use("com.android.billingclient.api.ProductDetails$PricingPhase");
    var Handler = Java.use("android.os.Handler");
    var Looper = Java.use("android.os.Looper");

    function S(o) { try { send(o); } catch (e) {} }
    var TAG = "_" + Date.now() + "_" + Math.floor(Math.random() * 100000);

    var chunks = [];
    for (var c = 0; c < PRODUCTS.length; c += CHUNK_SIZE) {
        chunks.push(PRODUCTS.slice(c, c + CHUNK_SIZE));
    }

    var nextChunkIdx = 0;
    var inFlight = 0;
    var finishedChunks = 0;
    var isDone = false;

    Java.classFactory.loader = null;
    var mainHandler = Handler.$new(Looper.getMainLooper());
    var R = Java.use("java.lang.Runnable");
    Java.classFactory.loader = dexLoader;

    var pl = Java.registerClass({
        name: "com.frida.scan.PL" + TAG, implements: [PurchasesUpdatedListener],
        methods: { onPurchasesUpdated: function () {} }
    }).$new();

    var bc = BillingClient.newBuilder(context).setListener(pl).enablePendingPurchases().build();

    var pdl = Java.registerClass({
        name: "com.frida.scan.PDL" + TAG, implements: [ProductDetailsResponseListener],
        methods: {
            onProductDetailsResponse: function (br, pdList) {
                onProducts(br, pdList);
            }
        }
    }).$new();

    var pumpRunnable = Java.registerClass({
        name: "com.frida.scan.QR" + TAG, implements: [R],
        methods: { run: function () { pump(); } }
    }).$new();

    function pump() {
        if (isDone) return;
        if (chunks.length === 0) {
            isDone = true;
            try { bc.endConnection(); } catch (e) {}
            S({ ev: "done" });
            return;
        }
        while (inFlight < CONCURRENCY && nextChunkIdx < chunks.length) {
            var batch = chunks[nextChunkIdx++];
            inFlight++;
            var arr = ArrayList.$new();
            for (var i = 0; i < batch.length; i++) {
                arr.add(QpdProduct.newBuilder().setProductId(batch[i]).setProductType("subs").build());
            }
            bc.queryProductDetailsAsync(
                QueryProductDetailsParams.newBuilder().setProductList(arr).build(),
                pdl
            );
        }
        if (finishedChunks >= chunks.length && !isDone) {
            isDone = true;
            try { bc.endConnection(); } catch (e) {}
            S({ ev: "done" });
        }
    }

    function onProducts(br, pdList) {
        try {
            if (pdList != null) {
                var list = Java.cast(pdList, List);
                S({ ev: "pd", code: br.getResponseCode(), n: list.size() });
                for (var i = 0; i < list.size(); i++) {
                    var pd = Java.cast(list.get(i), ProductDetails);
                    var pid = String(pd.getProductId());
                    var title = "";
                    try { title = String(pd.getTitle()); } catch (e) {}
                    var offers = pd.getSubscriptionOfferDetails();
                    if (offers == null) { S({ ev: "no_offers", product: pid }); continue; }
                    var ol = Java.cast(offers, List);
                    for (var j = 0; j < ol.size(); j++) {
                        var o = Java.cast(ol.get(j), SOD);
                        var oid = String(o.getOfferId());
                        var tok = String(o.getOfferToken());

                        var tagStr = "";
                        try {
                            var tags = Java.cast(o.getOfferTags(), List);
                            var ts = [];
                            for (var t = 0; t < tags.size(); t++) ts.push(String(tags.get(t)));
                            tagStr = ts.join(",");
                        } catch (e) {}

                        var phases = [];
                        var ph = Java.cast(o.getPricingPhases().getPricingPhaseList(), List);
                        for (var k = 0; k < ph.size(); k++) {
                            var p = Java.cast(ph.get(k), PP);
                            var micros = String(p.getPriceAmountMicros());
                            var cur = "";
                            try { cur = String(p.getPriceCurrencyCode()); } catch (e) {}
                            phases.push({
                                micros: micros, cur: cur,
                                period: String(p.getBillingPeriod()),
                                cycles: p.getBillingCycleCount(),
                                free: (micros === "0"),
                                fmt: String(p.getFormattedPrice())
                            });
                        }
                        S({ ev: "offer", product: pid, title: title, id: oid, token: tok,
                            tags: tagStr, phases: phases });
                    }
                }
            }
        } catch (e) {
            S({ ev: "batch_err", m: String(e) });
        }
        inFlight--;
        finishedChunks++;
        var doneSkus = Math.min(PRODUCTS.length, finishedChunks * CHUNK_SIZE);
        if (finishedChunks >= chunks.length) doneSkus = PRODUCTS.length;
        S({ ev: "progress", done: doneSkus, total: PRODUCTS.length,
            chunks_done: finishedChunks, chunks_total: chunks.length });
        mainHandler.post(pumpRunnable);
    }

    var sl = Java.registerClass({
        name: "com.frida.scan.SL" + TAG, implements: [BillingClientStateListener],
        methods: {
            onBillingSetupFinished: function (r) {
                S({ ev: "setup", code: r.getResponseCode() });
                if (r.getResponseCode() !== 0) {
                    isDone = true;
                    S({ ev: "query_err", m: "setup:" + r.getResponseCode() });
                    return;
                }
                mainHandler.post(pumpRunnable);
            },
            onBillingServiceDisconnected: function () {
                if (!isDone) {
                    isDone = true;
                    S({ ev: "query_err", m: "disc" });
                }
            }
        }
    }).$new();

    bc.startConnection(sl);
});
setInterval(function () {}, 1000);
