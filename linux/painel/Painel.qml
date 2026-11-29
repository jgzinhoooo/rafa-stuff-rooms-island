import QtQuick
import QtQuick.Window
import QtQml.XmlListModel
import org.kde.layershell as Layer

Window {
    id: win
    property bool aberto: false
    property string tempo: "Carregando previsão…"
    property int indice: 0
    screen: Qt.application.screens.find(s => /^HDMI/.test(s.name)) || Qt.application.screens[0]
    visible: true
    title: "Notícias e clima"
    color: "transparent"
    width: aberto ? 352 : 20
    height: aberto ? 274 : 70
    Layer.Window.anchors: Layer.Window.AnchorLeft
    Layer.Window.layer: Layer.Window.LayerTop
    Layer.Window.keyboardInteractivity: Layer.Window.KeyboardInteractivityNone
    Layer.Window.scope: "jgzin-noticias"
    function atualizarTempo() {
        let r = new XMLHttpRequest()
        r.open("GET","https://api.open-meteo.com/v1/forecast?latitude=-23.55&longitude=-46.63&current=temperature_2m&daily=temperature_2m_max,temperature_2m_min&timezone=America%2FSao_Paulo&forecast_days=1")
        r.onreadystatechange = function() {
            if (r.readyState !== XMLHttpRequest.DONE) return
            try {
                let d = JSON.parse(r.responseText)
                tempo = Math.round(d.current.temperature_2m)+" °C    ↑ "+Math.round(d.daily.temperature_2m_max[0])+"°   ↓ "+Math.round(d.daily.temperature_2m_min[0])+"°"
            } catch(e) { tempo = "Previsão indisponível" }
        }
        r.send()
    }
    Component.onCompleted: atualizarTempo()
    XmlListModel {
        id: feed
        source: "https://agenciabrasil.ebc.com.br/rss/ultimasnoticias/feed.xml"
        query: "/rss/channel/item"
        XmlListModelRole { name: "headline"; elementName: "title" }
        XmlListModelRole { name: "linkUrl"; elementName: "link" }
    }
    Timer { interval: 900000; running: true; repeat: true; onTriggered: {feed.reload();win.atualizarTempo()} }
    Timer { interval: 7500; running: win.aberto && feed.count>1 && !noticia.containsMouse; repeat: true; onTriggered: win.indice=(win.indice+1)%Math.min(8,feed.count) }
    Timer { id: fechar; interval: 350; onTriggered: if (!hover.hovered) win.aberto=false }
    Rectangle {
        anchors.fill: parent
        radius: 10; color: "#f2212631"; border.color: "#49556b"
        HoverHandler { id: hover; onHoveredChanged: {if(hovered){fechar.stop();win.aberto=true}else fechar.restart()} }
        Text { anchors.centerIn: parent; visible: !win.aberto; text: "›"; color: "#9bc9ff"; font.pixelSize: 23 }
        Column {
            visible: win.aberto; x: 20; y: 18; width: 312; spacing: 8
            Text { text: "São Paulo · previsão de hoje"; color: "#bfd2e9"; font.pixelSize: 14 }
            Text { text: win.tempo; color: "white"; font.pixelSize: 25 }
            Rectangle { width: parent.width; height: 1; color: "#485366" }
            Text { text: "Agência Brasil"; color: "#9bc9ff"; font.pixelSize: 14 }
            Item {
                width: parent.width; height: 105
                ListView {
                    id: lista; anchors.fill: parent; model: feed; interactive: false; clip: true
                    currentIndex: win.indice; highlightRangeMode: ListView.StrictlyEnforceRange; highlightMoveDuration: 170
                    delegate: Text { required property string headline; required property string linkUrl; width: 312; height: 105; text: headline; textFormat: Text.PlainText; color: "white"; font.pixelSize: 20; wrapMode: Text.WordWrap; maximumLineCount: 4; elide: Text.ElideRight }
                }
                Text { visible: !feed.count; text: feed.status===XmlListModel.Loading?"Carregando notícias…":"Manchetes indisponíveis"; color: "#ccd4df" }
                MouseArea { id: noticia; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: if(lista.currentItem && /^https:\/\//.test(lista.currentItem.linkUrl)) Qt.openUrlExternally(lista.currentItem.linkUrl) }
            }
            Text { visible: feed.count>1; text: "Próxima manchete  →"; color: "#9bc9ff"; MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: win.indice=(win.indice+1)%Math.min(8,feed.count) } }
        }
    }
}
