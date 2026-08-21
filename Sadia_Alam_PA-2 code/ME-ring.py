from simulator import *
import random


class Host(Node):
    def __init__(self, sim, node_id, name=''):
        super().__init__(sim, node_id, name)
        self.host_id = node_id
        #next host in ring
        self.successor = None   
        #true while the host holds the token
        self.has_token = False 
        #true when the host is waiting to enter CS
        self.wants_cs = False   
        #true while the host is in the CS
        self.in_cs = False     
        #counter for message IDs
        self._msg_id = 0        

    def _next_msg_id(self):
        self._msg_id += 1
        return f'{self.host_id}-{self._msg_id}'

    def pass_token(self):
        """send the token to the successor"""
        self.has_token = False
        # Only keep the token circulating while at least one host still needs CS
        if self.sim.pending > 0:
            token_msg = Message(self._next_msg_id(), self, self.successor, 'TOKEN')
            self.send_message(self.successor, token_msg)

    def check_token(self):
        """called once at simulation start for the initial token holder. If already wanting CS, enter it otherwise start circulating the token"""
        if self.wants_cs:
            self.enter_CS()
        else:
            self.pass_token()

    def receive_message(self, frm, message, time):
        if message.mtype == 'TOKEN':
            #drop the token if all hosts have finished
            if self.sim.pending == 0:
                return
            self.has_token = True
            if self.wants_cs:
                #was waiting, now enter CS
                self.enter_CS()
            else:
                #doesn't want to enter CS so forward the token
                self.pass_token()

    def enter_CS(self):
        if not self.has_token:
            #If doesn't have the token yet, record the request and wait 
            self.wants_cs = True
            return

        #holds the token and enter the critical section
        self.wants_cs = True  
        self.in_cs = True
        print(f'{self.sim.time:5} :: Host {self.host_id:2} enters CS++++')

        # Be in CS for a random duration and then exit
        cs_duration = self.sim.rng.randint(10, 100)
        self.sim.call_after(cs_duration, self.exit_CS)

    def exit_CS(self):
        print(f'{self.sim.time:5} :: Host {self.host_id:2}  exits CS----')
        self.in_cs = False
        self.wants_cs = False
        self.sim.pending -= 1
        #release the token and pass it to the next host in the ring
        self.pass_token()


if __name__ == '__main__':
    sim = Simulator(debug=False, random_seed=1224)

    N = 10
    hosts = [Host(sim, i + 1) for i in range(N)]
    #counts how many hosts still need to exit CS
    sim.pending = N 

    #build the ring: host[i] 
    for i in range(N):
        hosts[i].successor = hosts[(i + 1) % N]

    #token starts with the first host
    hosts[0].has_token = True

    #hosts independently decides at a random time to enter CS
    for host in hosts:
        sim.call_after(sim.rng.randint(10, 100), host.enter_CS)

    sim.call_after(1, hosts[0].check_token)
    
    # Starts the simulation and runs forever; well technically until all events are done
    sim.run()

