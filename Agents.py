class Displayable:
    """Simple display class for debugging output"""
    
    def __init__(self):
        self.display_level = 1
    
    def display(self, level, message):
        """Display message if level <= current display level"""
        if level <= self.display_level:
            print(message)

class Agent(Displayable):
    def __init__(self):
        super().__init__()
    
    def initial_action(self, percept):
        """return the initial action"""
        return self.select_action(percept)
    
    def select_action(self, percept):
        """return the next action and update internal state
        given percept 
        percept is variable: value dictionary"""
        raise NotImplementedError("select_action must be implemented by subclass")
    
class Environment(Displayable):
    def __init__(self):
        super().__init__()
    
    def initial_percept(self):
        """returns the initial percept for the agent"""
        raise NotImplementedError("initial_percept must be implemented by subclass")
    
    def do(self, action):
        """does the action in the environment
        returns the next percept"""
        raise NotImplementedError("do must be implemented by subclass")
    
class Simulate:
    """Simulate the interaction between the agent and 
    the environment for n time steps"""
    
    def __init__(self, agent, environment):
        self.agent = agent
        self.env = environment
        self.percept = self.env.initial_percept()
        self.percept_history = [self.percept]
        self.action_history = []
        self.time = 0

    def go(self, n):
        for i in range(n):
            action = self.agent.select_action(self.percept)
            self.action_history.append(action)
            
            self.percept = self.env.do(action)
            self.percept_history.append(self.percept)
            
            self.time += 1
            
            # Optional: Display progress every 10 steps
            if i % 10 == 0:
                self.agent.display(2, f"Step {self.time}: action={action}, percept={self.percept}")