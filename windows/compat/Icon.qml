import QtQuick

Item {
    property string source
    property bool isMask: false
    property color color: "white"

    readonly property var imageSources: ({
        "com.discordapp.Discord": Qt.resolvedUrl("../icons/discord.svg"),
        "com.valvesoftware.Steam": Qt.resolvedUrl("../icons/steam.svg"),
        "system-file-manager": Qt.resolvedUrl("../icons/folder.svg"),
        "media-skip-backward-symbolic": Qt.resolvedUrl("../icons/prev.svg"),
        "media-skip-forward-symbolic": Qt.resolvedUrl("../icons/next.svg"),
        "media-playback-pause-symbolic": Qt.resolvedUrl("../icons/pause.svg"),
        "media-playback-start-symbolic": Qt.resolvedUrl("../icons/play.svg"),
        "view-media-playlist": Qt.resolvedUrl("../icons/playlist.svg"),
        "media-playlist-repeat": Qt.resolvedUrl("../icons/repeat.svg"),
        "audio-input-microphone-symbolic": Qt.resolvedUrl("../icons/mic.svg"),
        "camera-web-symbolic": Qt.resolvedUrl("../icons/camera.svg")
    })

    readonly property string resolvedImage: source.indexOf(".svg") >= 0
        ? source
        : (imageSources[source] || Qt.resolvedUrl("../icons/unknown.svg"))

    Image {
        anchors.fill: parent
        source: parent.resolvedImage
        sourceSize: Qt.size(Math.max(32, width * 2), Math.max(32, height * 2))
        fillMode: Image.PreserveAspectFit
        smooth: true
        mipmap: true
    }
}
