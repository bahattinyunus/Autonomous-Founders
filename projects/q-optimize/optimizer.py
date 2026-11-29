import time
import random
from datetime import datetime

class EnergyOptimizer:
    def __init__(self):
        print(f"[{datetime.now()}] Q-Optimize Enerji Motoru başlatılıyor...")
        self.state = {"load": 75, "temperature": 22, "energy_price": 0.12}

    def get_action(self):
        """
        RL modelinden (PPO/DQN) aksiyon alır.
        """
        # Mock aksiyon: 0 (Değiştirme), 1 (Kıs), 2 (Artır)
        return random.choice([0, 1, 2])

    def step(self):
        action = self.get_action()
        actions_map = {0: "Sabit Tut", 1: "Yükü Kıs", 2: "Yükü Artır"}
        
        print(f"[{datetime.now()}] Mevcut Yük: %{self.state['load']} | Aksiyon: {actions_map[action]}")
        
        # Simülasyon: Aksiyona göre yük değişimi
        if action == 1:
            self.state["load"] -= 5
        elif action == 2:
            self.state["load"] += 5
        
        self.state["load"] = max(0, min(100, self.state["load"]))

    def run(self):
        print(f"[{datetime.now()}] Otonom optimizasyon döngüsü aktif...")
        try:
            while True:
                self.step()
                time.sleep(3)
        except KeyboardInterrupt:
            print("\nOptimizasyon durduruldu.")

if __name__ == "__main__":
    optimizer = EnergyOptimizer()
    optimizer.run()
