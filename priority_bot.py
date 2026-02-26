import pygame
import heapq
import random

# ---------------- CONFIG ----------------

GRID = 20
CELL = 30
SIZE = GRID * CELL

START = (0,0)
END = (0,0)

OBSTACLES = 50
SHOP_COUNT = 5

# Colors
WHITE=(255,255,255)
BLACK=(0,0,0)
GRAY=(180,180,180)
GREEN=(0,200,0)
BLUE=(0,0,255)
RED=(255,0,0)
ORANGE=(255,165,0)

# ---------------------------------------


def manhattan(a,b):
    return abs(a[0]-b[0])+abs(a[1]-b[1])


# A*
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

class Simulator:

    def __init__(self):
        self.reset()


    def reset(self):

        # Obstacles
        self.blocks=set()

        while len(self.blocks)<OBSTACLES:

            p=(random.randint(0,19),
               random.randint(0,19))

            if p!=START:
                self.blocks.add(p)


        # Shops (unique priorities)
        self.shops=[]

        priorities=list(range(1,SHOP_COUNT+1))
        priorities.reverse()        # 5,4,3,2,1
        random.shuffle(priorities)

        while len(self.shops)<SHOP_COUNT:

            p=(random.randint(0,19),
               random.randint(0,19))

            if p not in self.blocks and p!=START:

                self.shops.append({
                    "pos":p,
                    "priority":priorities.pop(),
                    "done":False
                })


        # Sort ONCE (lock route)
        self.delivery_order=sorted(
            self.shops,
            key=lambda s:(
                -s["priority"],
                manhattan(START,s["pos"])
            )
        )

        self.queue=[s["pos"] for s in self.delivery_order]
        self.queue.append(END)   # return depot

        self.pos=START
        self.path=[]
        self.index=0
        self.finished=False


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

            # Mark delivered
            for s in self.shops:
                if s["pos"]==self.pos:
                    s["done"]=True


            self.index+=1
            self.plan()


        if self.path:
            self.pos=self.path.pop(0)


# ---------------------------------------

pygame.init()

screen=pygame.display.set_mode((SIZE,SIZE))
pygame.display.set_caption("Stable Priority Delivery Bot")

font=pygame.font.SysFont(None,22)
clock=pygame.time.Clock()

sim=Simulator()
sim.plan()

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
                sim.plan()


    sim.move()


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
        screen.blit(txt,(s["pos"][0]*CELL+8,
                         s["pos"][1]*CELL+5))


    # Depot
    pygame.draw.rect(
        screen,
        RED,
        (START[0]*CELL,
         START[1]*CELL,
         CELL,CELL)
    )


    # Bot
    pygame.draw.circle(
        screen,
        ORANGE,
        (sim.pos[0]*CELL+CELL//2,
         sim.pos[1]*CELL+CELL//2),
        CELL//3
    )


    if sim.finished:

        msg=font.render("Finished! Press R",True,RED)
        screen.blit(msg,(10,10))


    pygame.display.update()


pygame.quit()