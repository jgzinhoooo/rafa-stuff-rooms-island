# Rafa Stuff Rooms Island

Ilha para desktop com futebol ao vivo, prévias animadas e controles de música. A interface Qt Quick é compartilhada entre o Arch Linux e o porte experimental para Windows.

## Windows 10 e 11

Instale Python 3.11 de 64 bits com o Python Launcher. Extraia o projeto em uma pasta e dê dois cliques em **Iniciar-Windows.cmd**. A primeira abertura baixa as dependências. A ilha aparece no alto do monitor principal. Pelo ícone na bandeja, você pode rodar a prévia de futebol ou sair.

O porte inclui placares e animações, atalhos, indicador de bateria fraca e integração com sessões de mídia do Windows para título, artista, pausa e troca de faixa. A disponibilidade dos dados depende do player. Capa de álbum, sensores térmicos, detecção de jogos, privacidade, clima e alertas locais ainda precisam de integração com o Windows.

## Arch Linux

A pasta island contém a interface, os escudos, os retratos das prévias e os coletores. A pasta linux guarda o lançador Qt/LayerShell, a integração D-Bus, o painel de notícias e clima, o efeito de borda e os serviços de usuário do systemd.

## Verificação

O fluxo em .github/workflows/windows.yml instala as dependências no Windows e abre a interface com a prévia. A verificação de sessão multimídia, bandeja e posicionamento em múltiplos monitores exige teste interativo.
