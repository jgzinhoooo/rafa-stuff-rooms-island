#include <cmath>
#include <QGuiApplication>
#include <QRasterWindow>
#include <QPainter>
#include <QPainterPath>
#include <QScreen>
#include <QTimer>
#include <QElapsedTimer>
#include <QProcess>
#include <LayerShellQt/Window>
class Edge : public QRasterWindow {
    QElapsedTimer time;
    QTimer frames;
    bool red=false;
public:
    Edge() {
        auto fmt=format(); fmt.setAlphaBufferSize(8); setFormat(fmt);
        setFlags(Qt::FramelessWindowHint|Qt::WindowTransparentForInput|Qt::WindowDoesNotAcceptFocus);
        auto layer=LayerShellQt::Window::get(this);
        layer->setScope("jgzin-edge");
        layer->setAnchors(LayerShellQt::Window::Anchors(LayerShellQt::Window::AnchorTop)|LayerShellQt::Window::AnchorLeft);
        layer->setExclusiveZone(-1);
        layer->setLayer(LayerShellQt::Window::LayerOverlay);
        layer->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityNone);
        connect(&frames,&QTimer::timeout,this,[this]{if(time.elapsed()>2400){frames.stop();hide();}else update();});
    }
    void pulse(bool storm=false){
        if(!storm && isVisible() && time.isValid() && (red || time.elapsed()<650))return;
        red=storm;
        auto s=qGuiApp->primaryScreen();
        if(!s)return;
        setScreen(s); LayerShellQt::Window::get(this)->setScreen(s);resize(s->size());
        if(storm)qInfo("Borda vermelha: alerta da ilha");
        time.restart(); show(); update(); frames.start(32);
    }
    void paintEvent(QPaintEvent*) override {
        QPainter p(this);p.setCompositionMode(QPainter::CompositionMode_Source);p.fillRect(QRect(QPoint(),size()),Qt::transparent);
        p.setCompositionMode(QPainter::CompositionMode_SourceOver);p.setRenderHint(QPainter::Antialiasing);
        double t=qBound(0.0,time.elapsed()/2400.0,1.0);
        p.setOpacity(qMin(1.,qMin(t*12,(1-t)*8)));
        QPainterPath path;path.addRoundedRect(QRectF(3,3,width()-6,height()-6),16,16);
        p.setPen(QPen(red?QColor(255,32,45,185):QColor(102,107,255,100),3));p.drawPath(path);
        const double length=path.length();
        for(int i=0;i<52;i++){
            double a=t-0.24+(i/52.)*.24;a-=std::floor(a);
            double b=qMin(.999999,a+.005);
            auto segment=path.trimmed(a,b);
            QColor c=QColor::fromHsvF(red?0.0:.77-.26*i/51.,red?.90:.78,1.,.08+.92*i/51.);
            p.setPen(QPen(c,4,Qt::SolidLine,Qt::RoundCap));p.drawPath(segment);
        }
    }
};
int main(int argc,char **argv){
 QGuiApplication app(argc,argv);app.setQuitOnLastWindowClosed(false);Edge edge;QProcess events;
 QObject::connect(&events,&QProcess::readyReadStandardOutput,&app,[&]{while(events.canReadLine()){auto l=events.readLine();if(!l.startsWith("mc"))continue; if(l.contains("weatherAlert"))edge.pulse(true); else if(l.contains("Notify"))edge.pulse();}});
 QObject::connect(&events,&QProcess::finished,&app,[]{QCoreApplication::exit(1);});
 events.start("/usr/bin/stdbuf",{"-oL","/usr/bin/dbus-monitor","--session","--profile","type='method_call',path='/org/freedesktop/Notifications',interface='org.freedesktop.Notifications',member='Notify'","type='method_call',destination='br.jgzin.Island',path='/Island',interface='br.jgzin.Island',member='weatherAlert'"});return app.exec();
}
