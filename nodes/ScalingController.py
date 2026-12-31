from nodes.ScalableEdgeNode import ScalableEdgeNode


class ScalingController:

    def __init__(self, edge_node: ScalableEdgeNode):

        self.is_cooldown: bool = False
        self.edge_node = edge_node


    def start_cooldown(self) -> float:
        """
        :return: ritorna il tempo di cooldown
        """
        self.is_cooldown = True

        return 3.00

    def end_cooldown(self):
        self.is_cooldown = False

    def should_scale_out(self) -> bool:


    def should_scale_in(self) -> bool:
