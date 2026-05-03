require([
  "esri/config",
  "esri/WebMap",
  "esri/views/MapView",
  "esri/widgets/Legend",
  "esri/widgets/Expand",
  "esri/widgets/Search",
  "esri/widgets/Home",
  "esri/widgets/ScaleBar",
], function (
  esriConfig,
  WebMap,
  MapView,
  Legend,
  Expand,
  Search,
  Home,
  ScaleBar
) {
  // ArcGIS Online の認証に API キーを使用
  esriConfig.apiKey = APP_CONFIG.apiKey;

  // ArcGIS Online で作成したウェブマップをIDで読み込む
  const webmap = new WebMap({
    portalItem: {
      id: APP_CONFIG.webMapId,
    },
  });

  const view = new MapView({
    container: "viewDiv",
    map: webmap,
    center: APP_CONFIG.center,
    zoom: APP_CONFIG.zoom,
    // ヘッダー分の余白
    padding: { top: 52 },
  });

  view.when(() => {
    // ウェブマップのタイトルをヘッダーに表示
    const title = webmap.portalItem.title;
    document.getElementById("map-title").textContent = title;

    // 凡例ウィジェット（折りたたみ可能）
    const legend = new Legend({ view });
    const legendExpand = new Expand({
      view,
      content: legend,
      expanded: false,
      expandTooltip: "凡例を表示",
    });

    // 検索ウィジェット
    const search = new Search({ view });

    // ホームボタン（初期範囲に戻る）
    const home = new Home({ view });

    // スケールバー
    const scalebar = new ScaleBar({
      view,
      unit: "metric",
    });

    view.ui.add(search, "top-right");
    view.ui.add(home, "top-left");
    view.ui.add(legendExpand, "bottom-left");
    view.ui.add(scalebar, "bottom-right");
  });
});
