import QtQuick
Item {
    property string source
    property bool isMask: false
    property color color: "white"
    readonly property var symbols: ({
        "media-skip-backward-symbolic":"⏮", "media-skip-forward-symbolic":"⏭",
        "media-playback-pause-symbolic":"Ⅱ", "media-playback-start-symbolic":"▶",
        "view-media-playlist":"☰", "media-playlist-repeat":"↻",
        "audio-input-microphone-symbolic":"🎙", "camera-web-symbolic":"📷",
        "com.discordapp.Discord":"🎮", "com.valvesoftware.Steam":"♨", "system-file-manager":"📁"
    })
    Text { anchors.centerIn: parent; text: parent.symbols[parent.source] || "♫"; color: parent.color; font.pixelSize: Math.max(10,parent.height * 0.8) }
}
