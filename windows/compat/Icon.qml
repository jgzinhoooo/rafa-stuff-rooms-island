import QtQuick

Item {
    property string source
    property bool isMask: false
    property color color: "white"

    readonly property var imageSources: ({
        "com.discordapp.Discord": Qt.resolvedUrl("../icons/discord.svg"),
        "com.valvesoftware.Steam": Qt.resolvedUrl("../icons/steam.svg"),
        "system-file-manager": Qt.resolvedUrl("../icons/folder.svg")
    })
    readonly property string resolvedImage: source.indexOf(".svg") >= 0
        ? source
        : (imageSources[source] || "")

    readonly property var symbols: ({
        "media-skip-backward-symbolic":"⏮",
        "media-skip-forward-symbolic":"⏭",
        "media-playback-pause-symbolic":"Ⅱ",
        "media-playback-start-symbolic":"▶",
        "view-media-playlist":"☰",
        "media-playlist-repeat":"↻"
    })

    Image {
        anchors.fill: parent
        visible: parent.resolvedImage !== ""
        source: parent.resolvedImage
        sourceSize: Qt.size(Math.max(32, width * 2), Math.max(32, height * 2))
        fillMode: Image.PreserveAspectFit
        smooth: true
    }

    Text {
        anchors.centerIn: parent
        visible: parent.resolvedImage === ""
        text: parent.symbols[parent.source] || "♫"
        color: parent.color
        font.pixelSize: Math.max(10, parent.height * 0.8)
        font.family: "Segoe UI Symbol"
    }
}
