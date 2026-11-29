# Rafa Stuff Rooms Island

Ilha para desktop com futebol ao vivo, prévias animadas e controles de música. A interface Qt Quick é compartilhada entre o Arch Linux e o porte experimental para Windows.

## Windows 10 e 11

Para instalar, extraia o projeto e abra **Island-Installer.cmd**. O **Island Installer** cria o ambiente Python, instala as dependências e cria atalhos no menu Iniciar.

Depois da instalação, use **Island Config** para escolher:

- times acompanhados;
- competições;
- alertas de gol, início, fim e notícias;
- posição da ilha;
- modo compacto;
- inicialização com o Windows.

As preferências ficam salvas em \`%APPDATA%\\Rafa Stuff Rooms\\Island\\config.json\`. Para iniciar manualmente sem o instalador, ainda é possível usar **Iniciar-Windows.cmd**.

O porte inclui placares e animações, atalhos, indicador de bateria fraca e integração com sessões de mídia do Windows para título, artista, pausa e troca de faixa. A disponibilidade dos dados depende do player. Capa de álbum, sensores térmicos, detecção de jogos, privacidade, clima e alertas locais ainda precisam de integração com o Windows.

## Arch Linux

A pasta island contém a interface, os escudos, os retratos das prévias e os coletores. A pasta linux guarda o lançador Qt/LayerShell, a integração D-Bus, o painel de notícias e clima, o efeito de borda e os serviços de usuário do systemd.

## Verificação

O fluxo em .github/workflows/windows.yml instala as dependências no Windows e abre a interface com a prévia. A verificação de sessão multimídia, bandeja e posicionamento em múltiplos monitores exige teste interativo.
