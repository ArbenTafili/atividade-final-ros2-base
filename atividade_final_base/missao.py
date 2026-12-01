#!/usr/bin/env python3
"""
Esqueleto da Atividade Final: TurtleBot3 Waffle + Nav2 coletando POIs.

O que ja esta pronto ("encanacao" do ROS 2):
  - leitura do mapa (/map) e conversao celula <-> coordenada;
  - posicao do robo no mapa (TF map -> base_link, vinda do AMCL);
  - BasicNavigator inicializado como no template do professor;
  - desenho dos POIs no RViz (topico /pois, tipo MarkerArray).

O que falta (procure por TODO):
  1. sortear um POI numa posicao aleatoria e valida do mapa;
  2. criar um POI novo a cada 15 s;
  3. escolher o POI mais proximo do robo;
  4. enviar esse POI ao Nav2;
  5. detectar a chegada, marcar como coletado e remover da lista;
  6. trocar de alvo se surgir um POI mais perto.
"""
import math
import random  # noqa: F401  (voce vai usar no TODO 1)
import threading
import time

from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult  # noqa: F401
from nav_msgs.msg import OccupancyGrid
import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from tf2_ros import Buffer, TransformListener
import tf_transformations
from visualization_msgs.msg import Marker, MarkerArray


def create_pose_stamped(navigator, position_x, position_y, rotation_z):
    """Monta um PoseStamped no frame 'map' (igual ao template do professor)."""
    q_x, q_y, q_z, q_w = tf_transformations.quaternion_from_euler(0.0, 0.0, rotation_z)
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = position_x
    pose.pose.position.y = position_y
    pose.pose.orientation.x = q_x
    pose.pose.orientation.y = q_y
    pose.pose.orientation.z = q_z
    pose.pose.orientation.w = q_w
    return pose


class Missao(Node):
    """Guarda o mapa, a lista de POIs e sabe onde o robo esta."""

    def __init__(self):
        super().__init__('missao_pois')
        self.declare_parameter('periodo_s', 15.0)
        self.declare_parameter('raio_chegada', 0.30)
        self.periodo = float(self.get_parameter('periodo_s').value)
        self.raio_chegada = float(self.get_parameter('raio_chegada').value)

        self.lock = threading.Lock()   # o timer roda em outra thread que o laco principal
        self.mapa = None               # nav_msgs/OccupancyGrid
        self.pois = []                 # TODO: escolha a estrutura (lista de (x, y)? dict com id?)

        # /map do map_server e "latched" (transient local): precisa deste QoS
        qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                         durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(OccupancyGrid, '/map', self.ao_receber_mapa, qos)
        self.pub_marcadores = self.create_publisher(MarkerArray, '/pois', qos)

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

        # TODO 2: crie um timer que chame self.gerar_poi a cada self.periodo segundos.
        #   Dica: self.create_timer(periodo, funcao). Com use_sim_time: true (params.yaml),
        #   o timer conta o tempo da SIMULACAO, nao o do relogio.

    # ---------------- Mapa ----------------
    def ao_receber_mapa(self, msg: OccupancyGrid):
        with self.lock:
            self.mapa = msg
        info = msg.info
        self.get_logger().info(f'Mapa: {info.width}x{info.height} celulas de {info.resolution} m')

    def valor_celula(self, linha, coluna):
        """0 = livre, 100 = ocupado, -1 = desconhecido (fora do mapa devolve -1)."""
        m = self.mapa
        if not (0 <= linha < m.info.height and 0 <= coluna < m.info.width):
            return -1
        return m.data[linha * m.info.width + coluna]

    def celula_para_xy(self, linha, coluna):
        """Centro da celula em metros, no frame map."""
        info = self.mapa.info
        x = info.origin.position.x + (coluna + 0.5) * info.resolution
        y = info.origin.position.y + (linha + 0.5) * info.resolution
        return x, y

    def xy_para_celula(self, x, y):
        info = self.mapa.info
        coluna = int(math.floor((x - info.origin.position.x) / info.resolution))
        linha = int(math.floor((y - info.origin.position.y) / info.resolution))
        return linha, coluna

    # ---------------- Robo ----------------
    def posicao_robo(self):
        """(x, y) do robo no mapa, ou None se ainda nao estiver localizado."""
        try:
            t = self.tf_buffer.lookup_transform('map', 'base_link', Time())
        except Exception:
            return None
        return t.transform.translation.x, t.transform.translation.y

    # ---------------- POIs ----------------
    def gerar_poi(self):
        """Chamado pelo timer: cria um POI novo numa posicao aleatoria e valida."""
        if self.mapa is None:
            return
        # TODO 1: sortear uma posicao VALIDA:
        #   - celula livre (valor_celula == 0);
        #   - longe de paredes/pilares: confira as celulas vizinhas num raio (ex.: 0.3 m);
        #   - (melhor ainda) alcancavel a partir do robo.
        #   Depois adicione o POI em self.pois (use self.lock) e chame self.publicar_marcadores().
        self.get_logger().warn('TODO 1: gerar_poi ainda nao foi implementado',
                               throttle_duration_sec=30.0)

    def publicar_marcadores(self, alvo=None):
        """Desenha os POIs no RViz (Add > By topic > /pois > MarkerArray). Alvo em laranja."""
        with self.lock:
            pontos = list(self.pois)
        arr = MarkerArray()
        limpar = Marker()
        limpar.action = Marker.DELETEALL
        arr.markers.append(limpar)
        for i, (x, y) in enumerate(pontos):
            mk = Marker()
            mk.header.frame_id = 'map'
            mk.ns, mk.id, mk.type, mk.action = 'pois', i, Marker.CYLINDER, Marker.ADD
            mk.pose.position.x, mk.pose.position.y, mk.pose.position.z = x, y, 0.05
            mk.pose.orientation.w = 1.0
            mk.scale.x = mk.scale.y = 0.3
            mk.scale.z = 0.1
            laranja = alvo is not None and (x, y) == alvo
            mk.color.r, mk.color.g, mk.color.b, mk.color.a = \
                (1.0, 0.5, 0.0, 1.0) if laranja else (0.1, 0.8, 0.2, 0.9)
            arr.markers.append(mk)
        self.pub_marcadores.publish(arr)


def main():
    rclpy.init()
    missao = Missao()

    # O no da missao roda numa thread propria (mapa, TF e timer);
    # o BasicNavigator "gira" sozinho dentro das chamadas dele.
    executor = SingleThreadedExecutor()
    executor.add_node(missao)
    threading.Thread(target=executor.spin, daemon=True).start()

    # --- Init ROS2 communications and Simple Commander API ---
    nav = BasicNavigator()
    nav.set_parameters([Parameter('use_sim_time', Parameter.Type.BOOL, True)])

    # --- Set initial pose --- (spawn do turtlebot3_world: -2.0, -0.5)
    nav.setInitialPose(create_pose_stamped(nav, -2.0, -0.5, 0.0))

    # --- Wait for Nav2 ---
    nav.waitUntilNav2Active()
    missao.get_logger().info('Nav2 ativo, missao iniciada.')

    alvo = None  # POI que o robo esta buscando
    try:
        while rclpy.ok():
            pos = missao.posicao_robo()
            if pos is None:
                time.sleep(0.2)
                continue

            # TODO 3: entre os POIs ativos, ache o mais proximo de pos (dica: math.hypot).

            # TODO 4: se o alvo mudou, envie ao Nav2:
            #   nav.goToPose(create_pose_stamped(nav, x, y, angulo))
            #   e chame missao.publicar_marcadores(alvo) para pintar o alvo de laranja.

            # TODO 5: detecte a chegada no POI selecionado:
            #   - nav.isTaskComplete() e nav.getResult() == TaskResult.SUCCEEDED, ou
            #   - distancia ate o alvo < missao.raio_chegada.
            #   Marque como coletado, remova da lista e volte a escolher o mais proximo.

            # TODO 6: se um POI novo ficar mais perto que o alvo atual, troque o objetivo
            #   (enviar um goToPose novo substitui o anterior no Nav2).

            time.sleep(0.1)
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
