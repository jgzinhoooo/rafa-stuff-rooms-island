import QtQuick
Item {
    property string name: "unknown"
    property bool smooth: true
    Image {
        anchors.fill: parent
        source: Qt.resolvedUrl("icons/" + (parent.name || "unknown") + ".svg")
        fillMode: Image.PreserveAspectFit
        sourceSize: Qt.size(Math.max(32, width * 2), Math.max(32, height * 2))
        smooth: parent.smooth
        mipmap: true
    }
}
