#include <QObject>
#include <QProcess>
#include <QCoreApplication>
#include <QJsonDocument>
#include <QTimer>
#include <QDBusConnection>
class Bridge : public QObject {
 Q_OBJECT
 Q_CLASSINFO("D-Bus Interface","br.jgzin.Island")
 QProcess poll;
 QTimer debounce;
 bool pending=false;
 QString script() const { return QCoreApplication::applicationDirPath()+"/status.py"; }
public:
 bool gaming=false;
 Bridge(){
  auto bus=QDBusConnection::sessionBus();bus.registerService("br.jgzin.Island");bus.registerObject("/Island",this,QDBusConnection::ExportScriptableSlots);
  debounce.setSingleShot(true);
  debounce.setInterval(70);
  connect(&debounce,&QTimer::timeout,this,&Bridge::refresh);
  bus.connect(QString(),"/org/mpris/MediaPlayer2","org.freedesktop.DBus.Properties","PropertiesChanged",this,SLOT(mediaChanged(QString,QVariantMap,QStringList)));
  bus.connect("org.freedesktop.DBus","/org/freedesktop/DBus","org.freedesktop.DBus","NameOwnerChanged",this,SLOT(ownerChanged(QString,QString,QString)));
  connect(&poll,&QProcess::finished,this,[this](int code,QProcess::ExitStatus){if(code==0){auto doc=QJsonDocument::fromJson(poll.readAllStandardOutput());if(doc.isObject())emit updated(doc.toVariant().toMap());}if(pending){pending=false;debounce.start();}});
  QDBusConnection::sessionBus().connect("org.freedesktop.ScreenSaver","/ScreenSaver","org.freedesktop.ScreenSaver","ActiveChanged",this,SLOT(lockChanged(bool)));
  auto timer=new QTimer(this);connect(timer,&QTimer::timeout,this,&Bridge::refresh);timer->start(4500);QTimer::singleShot(300,this,&Bridge::refresh);
 }
 Q_INVOKABLE void refresh(){if(poll.state()==QProcess::NotRunning)poll.start("/usr/bin/python3",{script()});else pending=true;}
 Q_INVOKABLE void act(QString name,QString player=""){
  QProcess::startDetached("/usr/bin/python3",{script(),name,player});QTimer::singleShot(500,this,&Bridge::refresh);
 }
public slots:
 void mediaChanged(QString iface,QVariantMap changed,QStringList invalid){
   if(iface!="org.mpris.MediaPlayer2.Player")return;
   for(const auto &key:{"Metadata","PlaybackStatus"})if(changed.contains(key)||invalid.contains(key)){debounce.start();break;}
 }
 void ownerChanged(QString name,QString,QString){if(name.startsWith("org.mpris.MediaPlayer2."))debounce.start();}

 Q_SCRIPTABLE void previewFootball(){emit preview();}
 Q_SCRIPTABLE void weatherAlert(QString message){emit storm(message);}
 Q_SCRIPTABLE void focusChanged(bool game){gaming=game;emit focused(game); }
 void lockChanged(bool locked){if(!locked)emit unlocked();}
signals:
 void preview();
 void storm(QString message);
 void focused(bool game);
 void updated(QVariantMap state);
 void unlocked();
};
