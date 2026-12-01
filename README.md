# Base da Atividade Final: TurtleBot3 + Nav2 coletando POIs

Esqueleto em ROS 2 Jazzy para a Atividade Final de Robótica e Veículos Autônomos (UFF).

**Já está pronto:** a leitura do mapa, a posição do robô, o Nav2 (`BasicNavigator`, como no template do professor), o desenho dos POIs no RViz e o launch da simulação.
**Falta você fazer:** a lógica da atividade. Procure por `TODO` em `atividade_final_base/missao.py`.

## O que cada TODO cobre no enunciado

| TODO | Enunciado |
|---|---|
| 1 | POIs em posições **aleatórias e válidas**, evitando obstáculos |
| 2 | **Um POI novo a cada 15 s** |
| 3 | Achar o POI **mais próximo** da posição atual |
| 4 | Enviar o mais próximo **como objetivo ao Nav2** |
| 5 | Ao **alcançar** o POI: coletado, removido da lista, vai ao próximo mais próximo |
| 6 | **Adaptar a rota** quando surgir um POI mais perto |

## Como rodar

Clone o repositório dentro de `~/ros2_ws/src` e compile:

```bash
cd ~/ros2_ws/src
git clone https://github.com/ArbenTafili/atividade-final-ros2-base.git
cd ~/ros2_ws
colcon build --symlink-install --packages-select atividade_final_base
source install/setup.bash
ros2 launch atividade_final_base simulacao.launch.py
```

Isso abre o `turtlebot3_world`, o Nav2 com o mapa oficial do TurtleBot3 e, 20 s depois, a missão. A pose inicial é enviada sozinha. No RViz, para ver os POIs: **Add → By topic → `/pois` → MarkerArray**.

## Dicas (problemas que aparecem na prática)

- **Tempo:** deixe `use_sim_time: true`. Os 15 s são contados no tempo da simulação. Num PC lento, a simulação roda mais devagar que o relógio, e isso é normal.
- **Mapa e Gazebo:** o mapa oficial (`turtlebot3_navigation2/map/map.yaml`) tem as mesmas coordenadas do Gazebo. Com um mapa próprio do Cartographer, a origem é onde o robô começou, então ajuste a pose inicial.
- **Posição do robô:** use o TF `map → base_link` (já está em `posicao_robo()`). Ele só existe depois que o AMCL recebe a pose inicial.
- **Ponto válido:** não basta a célula estar livre. Um POI colado num pilar fica dentro da zona de segurança do Nav2 (inflation), e o robô não consegue chegar. Confira se as células vizinhas também estão livres.
- **Trocar de alvo:** chamar `nav.goToPose(...)` de novo substitui o objetivo anterior no Nav2. Não precisa cancelar antes.
- **Threads:** o timer roda numa thread e o laço principal em outra. Use `self.lock` ao mexer na lista de POIs.

## Vídeo (enunciado)

Mais de 30 s e menos de 1 min, mostrando o robô coletar **pelo menos 3 POIs**. Se a simulação estiver lenta, grave a tela e acelere no editor, avisando na descrição que o vídeo está acelerado.
