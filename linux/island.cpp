#include "bridge.h"
#include <QQmlContext>
#include <QGuiApplication>
#include <QQuickView>
#include <QQmlEngine>
#include <QScreen>
#include <LayerShellQt/Window>
int main(int argc,char **argv){
 QGuiApplication app(argc,argv);
 app.setQuitOnLastWindowClosed(false);
 QQuickView view;
 view.setColor(Qt::transparent);
 view.setFlags(Qt::FramelessWindowHint|Qt::WindowDoesNotAcceptFocus);
 Bridge bridge;view.rootContext()->setContextProperty("islandBridge",&bridge);view.setResizeMode(QQuickView::SizeViewToRootObject);
 view.setSource(QUrl::fromLocalFile(QCoreApplication::applicationDirPath()+"/Dot.qml"));
 auto layer=LayerShellQt::Window::get(&view);
 layer->setScope("jgzin-island");
 layer->setAnchors(LayerShellQt::Window::AnchorTop);
 layer->setLayer(LayerShellQt::Window::LayerTop);
 layer->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityNone);
 auto update=[&](){if(bridge.gaming){view.hide();return;}for(auto screen:app.screens())if(screen->name()=="HDMI-A-1"){view.setScreen(screen);layer->setScreen(screen);view.show();return;}view.hide();};
 QObject::connect(&app,&QGuiApplication::screenAdded,&app,update);
 QObject::connect(&app,&QGuiApplication::screenRemoved,&app,update);
 QObject::connect(&bridge,&Bridge::focused,&view,update);
 update();return app.exec();
}
