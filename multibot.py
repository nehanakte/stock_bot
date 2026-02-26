import pygame
import heapq
import random

# ---------------- CONFIG ----------------

GRID = 20
CELL = 30
SIZE = GRID * CELL

DEPOTS = [(0,0),(19,19)]   # Two different starts

OBSTACLES = 45
SHOP_COUNT = 6
BOT_COUNT = 2

# Colors
WHITE=(255,255,255)
BLACK=(0,0,0)
GRAY=(170,170,170)
GREEN=(0,200,0)
BLUE=(0,0,255)
RED=(255,0,0)
ORANGE=(255,140,0)
PURPLE=(160,32,240)

BOT_COLORS=[ORANGE,PURPLE]

# ---------------------------------------


def manhattan(a,b):
    return abs(a[0]-b[0])+abs(a[1]-b[1])


# A* Pathfinding
def astar(start,goal,blocks):

    pq=[]
    heapq.heappush(pq,(0,start))

    came={}
    g={start:0}

    while pq:

        _,cur=heapq.heappop(pq)

        if cur==goal:

            path=[]
            while cur in came:
                path.append(cur)
                cur=came[cur]

            return path[::-1]


        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:

            nx=cur[0]+dx
            ny=cur[1]+dy
            nxt=(nx,ny)

            if 0<=nx<GRID and 0<=ny<GRID and nxt not in blocks:

                ng=g[cur]+1

                if nxt not in g or ng<g[nxt]:

                    g[nxt]=ng
                    f=ng+manhattan(nxt,goal)
                    heapq.heappush(pq,(f,nxt))
                    came[nxt]=cur

    return []


# ---------------------------------------

class Bot:

    def __init__(self,color,start):

        self.color=color
        self.start=start
        self.pos=start

        self.queue=[]
        self.path=[]
        self.index=0
        self.finished=False


    def assign_jobs(self,shops,blocks):

        shops.sort(key=lambda s:-s["priority"])

        self.queue=[s["pos"] for s in shops]
        self.queue.append(self.start)

        self.blocks=blocks

        self.plan()


    def plan(self):

        if self.index>=len(self.queue):
            self.finished=True
            return

        target=self.queue[self.index]

        self.path=astar(self.pos,target,self.blocks)


    def move(self):

        if self.finished:
            return


        if not self.path:

            self.index+=1
            self.plan()


        if self.path:
            self.pos=self.path.pop(0)


# ---------------------------------------

class Simulator:

    def __init__(self):
        self.reset()


    def reset(self):

        # Obstacles
        self.blocks=set()

        while len(self.blocks)<OBSTACLES:

            p=(random.randint(0,19),
               random.randint(0,19))

            if p not in DEPOTS:
                self.blocks.add(p)


        # Shops
        self.shops=[]

        priorities=list(range(1,SHOP_COUNT+1))
        priorities.reverse()
        random.shuffle(priorities)

        while len(self.shops)<SHOP_COUNT:

            p=(random.randint(0,19),
               random.randint(0,19))

            if p not in self.blocks and p not in DEPOTS:

                self.shops.append({
                    "pos":p,
                    "priority":priorities.pop(),
                    "done":False,
                    "owner":None
                })


        # Bots
        self.bots=[]

        for i in range(BOT_COUNT):

            self.bots.append(
                Bot(BOT_COLORS[i],DEPOTS[i])
            )


        # Assign shops properly
        self.assign_shops()


        for i,b in enumerate(self.bots):

            own=[s for s in self.shops if s["owner"]==i]

            b.assign_jobs(own,self.blocks)


    def assign_shops(self):

        for s in self.shops:

            dists=[]

            for i in range(BOT_COUNT):

                d=manhattan(DEPOTS[i],s["pos"])
                dists.append(d)

            s["owner"]=dists.index(min(dists))


    def update_delivery(self):

        for b in self.bots:

            for s in self.shops:

                if not s["done"] and b.pos==s["pos"]:
                    s["done"]=True


# ---------------------------------------

pygame.init()

screen=pygame.display.set_mode((SIZE,SIZE))
pygame.display.set_caption("Proper Multi-Bot Delivery")

font=pygame.font.SysFont(None,22)
clock=pygame.time.Clock()

sim=Simulator()

# ---------------------------------------

running=True

while running:

    clock.tick(8)

    for e in pygame.event.get():

        if e.type==pygame.QUIT:
            running=False

        if e.type==pygame.KEYDOWN:

            if e.key==pygame.K_r:
                sim.reset()


    for b in sim.bots:
        b.move()

    sim.update_delivery()


    # Draw
    screen.fill(WHITE)


    # Grid
    for x in range(GRID):
        for y in range(GRID):

            r=pygame.Rect(x*CELL,y*CELL,CELL,CELL)
            pygame.draw.rect(screen,GRAY,r,1)


    # Obstacles
    for b in sim.blocks:

        pygame.draw.rect(
            screen,
            BLACK,
            (b[0]*CELL,b[1]*CELL,CELL,CELL)
        )


    # Shops
    for s in sim.shops:

        color=GREEN if not s["done"] else GRAY

        pygame.draw.rect(
            screen,
            color,
            (s["pos"][0]*CELL,
             s["pos"][1]*CELL,
             CELL,CELL)
        )

        txt=font.render(str(s["priority"]),True,BLUE)
        screen.blit(txt,(s["pos"][0]*CELL+7,
                         s["pos"][1]*CELL+5))


    # Depots
    for d in DEPOTS:

        pygame.draw.rect(
            screen,
            RED,
            (d[0]*CELL,
             d[1]*CELL,
             CELL,CELL)
        )


    # Bots
    for b in sim.bots:

        pygame.draw.circle(
            screen,
            b.color,
            (b.pos[0]*CELL+CELL//2,
             b.pos[1]*CELL+CELL//2),
            CELL//3
        )


    pygame.display.update()


pygame.quit()