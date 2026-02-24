import random
import matplotlib.pyplot as plt
from Agents import Agent, Environment, Simulate, Displayable

# Define the missing utility function
def select_from_dist(distribution):
    """
    Select an item based on a probability distribution.
    distribution: dictionary with items as keys and probabilities as values
    """
    import random
    rand_val = random.random()
    cumulative = 0
    for item, prob in distribution.items():
        cumulative += prob
        if rand_val < cumulative:
            return item
    return list(distribution.keys())[-1]  # Fallback to last item

class TP_env(Environment):
    price_delta = [
        0,0,0,21,0,20,0,-64,0,0,23,0,0,0,-35,
        0,76,0,-41,0,0,0,21,0,5,0,5,0,0,0,5,0,-15,0,5,
        0,5,0,-115,0,115, 0,5,0,-15,0,5,0,5,0,0,0,5,0,
        -59,0,44,0,5,0,5,0,0,0,5,0,-65,50,0,5,0,5,0,0,
        0,5,0
    ]
    sd = 5 

    def __init__(self):
        """paper buying agent"""
        self.time = 0
        self.stock = 20
        self.stock_history = []
        self.price_history = []

    def initial_percept(self):
        """return initial percept"""
        self.stock_history.append(self.stock)
        self.price = round(234 + self.sd * random.gauss(0, 1))
        self.price_history.append(self.price)
        return {'price': self.price,
                'instock': self.stock}
    
    def do(self, action):
        """does action (buy) and 
        returns percept consisting of price and instock"""
        used = select_from_dist({6:0.1, 5:0.1, 4:0.1, 3:0.3, 2:0.2, 1:0.2})
        
        bought = action['buy']
        self.stock = max(0, self.stock + bought - used)  # Prevent negative stock
        self.stock_history.append(self.stock)
        
        self.time += 1
        self.price = round(self.price 
                           + self.price_delta[self.time % len(self.price_delta)] 
                           + self.sd * random.gauss(0, 1))
        self.price_history.append(self.price)
        
        return {'price': self.price,
                'instock': self.stock}
    
class TP_agent(Agent):
    def __init__(self):
        super().__init__()  # Call parent constructor
        self.spent = 0
        self.ave = 0
        self.last_price = 0
        self.instock = 0
        self.buy_history = []
    
    def select_action(self, percept):
        """return next action to carry out"""
        self.last_price = percept['price']
        self.ave = self.ave + (self.last_price - self.ave) * 0.05
        self.instock = percept['instock']
        
        if self.last_price < (0.9 * self.ave) and self.instock < 60:
            tobuy = 48
        elif self.instock < 12:
            tobuy = 12
        else:
            tobuy = 0
            
        self.spent += tobuy * self.last_price
        self.buy_history.append(tobuy)
        
        return {'buy': tobuy}
    
class Plot_History(object):
    """Set up the plot for history of price and number in stock"""
    
    def __init__(self, agent, env):
        self.agent = agent
        self.env = env
        plt.ion()
        self.fig, self.ax = plt.subplots(figsize=(10, 6))
        self.ax.set_xlabel("Time")
        self.ax.set_ylabel("Value")
        self.ax.grid(True, alpha=0.3)

    def plot_env_hist(self):
        """Plot history of price and instock"""
        num = len(self.env.stock_history)
        self.ax.clear()
        self.ax.plot(range(num), self.env.price_history, label="Price", linewidth=2, color='blue')
        self.ax.plot(range(num), self.env.stock_history, label="In Stock", linewidth=2, color='green')
        self.ax.set_xlabel("Time")
        self.ax.set_ylabel("Value")
        self.ax.legend()
        self.ax.grid(True, alpha=0.3)

    def plot_agent_hist(self):
        """Plot history of buying"""
        num = len(self.agent.buy_history)
        self.ax.bar(range(1, num+1), self.agent.buy_history, 
                   label="Bought", alpha=0.7, color='red', width=0.8)
        self.ax.legend()
        self.fig.canvas.draw()
        plt.pause(0.1)

    def show(self):
        """Display the plot"""
        plt.ioff()
        plt.show()

# Main execution
if __name__ == "__main__":
    # Create environment and agent
    env = TP_env()
    agent = TP_agent()
    
    # Run first simulation
    simulation = Simulate(agent, env)
    simulation.go(90)
    
    # Calculate and display average spending
    avg_spent = agent.spent / env.time if env.time > 0 else 0
    print(f"After 90 steps: Agent spent ${avg_spent:.2f} per time unit on average")
    
    # Continue simulation
    simulation.go(100)
    avg_spent = agent.spent / env.time if env.time > 0 else 0
    print(f"After 190 steps: Agent spent ${avg_spent:.2f} per time unit on average")
    print(f"Total spent: ${agent.spent:.2f}")
    
    # Plot results
    pl = Plot_History(agent, env)
    pl.plot_env_hist()
    pl.plot_agent_hist()
    pl.show()