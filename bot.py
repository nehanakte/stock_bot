import pygame
import random
import heapq
import itertools

# ---------------- CONFIG ----------------

GRID = 25
CELL = 28

WIDTH = GRID * CELL
HEIGHT = GRID * CELL

OBSTACLES = 120
SHOP_COUNT = 5

START = (0, 0)
END = (24, 24)

# ----------------------------------------

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Stock Delivery Bot")

clock = pygame.time.Clock()

# Colors
WHITE = (255,255,255)
BLACK = (0,0,0)
GRAY = (200,200,200)

GREEN = (0,255,0)
RED = (255,0,0)
BLUE = (0,0,255)
ORANGE = (255,165,0)
PURPLE = (150,0,150)


# ----------------------------------------
# Generate map
# ----------------------------------------

def generate_obstacles():

    obs = set()

    while len(obs) < OBSTACLES:

        x = random.randint(0, GRID-1)
        y = random.randint(0, GRID-1)

        if (x,y) not in [START, END]:
            obs.add((x,y))

    return obs


def generate_shops(obstacles):

    shops = set()

    while len(shops) < SHOP_COUNT:

        x = random.randint(1, GRID-2)
        y = random.randint(1, GRID-2)

        if (x,y) not in obstacles:
            shops.add((x,y))

    return list(shops)


obstacles = generate_obstacles()
shops = generate_shops(obstacles)


# ----------------------------------------
# A* PATHFINDER
# ----------------------------------------

def h(a,b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])


def astar(start,goal,obs):

    pq = []
    heapq.heappush(pq,(0,start))

    came = {}
    g = {start:0}

    while pq:

        _,cur = heapq.heappop(pq)

        if cur == goal:
            return build_path(came,cur)

        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:

            nb = (cur[0]+dx,cur[1]+dy)

            if not (0<=nb[0]<GRID and 0<=nb[1]<GRID):
                continue

            if nb in obs:
                continue

            ng = g[cur]+1

            if nb not in g or ng < g[nb]:

                g[nb]=ng
                f = ng + h(nb,goal)

                heapq.heappush(pq,(f,nb))
                came[nb]=cur

    return None


def build_path(came,cur):

    p=[cur]

    while cur in came:
        cur=came[cur]
        p.append(cur)

    return p[::-1]


# ----------------------------------------
# TSP ORDER
# ----------------------------------------

def best_order():

    points = shops.copy()

    best = None
    best_dist = 1e9

    for perm in itertools.permutations(points):

        total = 0
        cur = START

        ok=True

        for p in perm:

            path = astar(cur,p,obstacles)
            if not path:
                ok=False
                break

            total += len(path)
            cur = p

        last = astar(cur,END,obstacles)

        if not last:
            ok=False

        if ok:

            total+=len(last)

            if total<best_dist:
                best_dist=total
                best=perm

    return list(best)


order = best_order()


# ----------------------------------------
# Build full route
# ----------------------------------------

full_path = []
cur = START

for s in order:

    p = astar(cur,s,obstacles)
    full_path += p[1:]
    cur=s

p = astar(cur,END,obstacles)
full_path += p[1:]


# ----------------------------------------
# BOT
# ----------------------------------------

bot_index = 0
delivered = set()


# ----------------------------------------
# DRAW
# ----------------------------------------

def draw():

    screen.fill(WHITE)

    # grid
    for x in range(GRID):
        for y in range(GRID):

            r = pygame.Rect(x*CELL,y*CELL,CELL,CELL)
            pygame.draw.rect(screen,GRAY,r,1)


    # obstacles
    for x,y in obstacles:
        pygame.draw.rect(
            screen,
            BLACK,
            (x*CELL,y*CELL,CELL,CELL)
        )


    # shops
    for s in shops:

        col = ORANGE

        if s in delivered:
            col = PURPLE

        pygame.draw.rect(
            screen,
            col,
            (s[0]*CELL+4,s[1]*CELL+4,CELL-8,CELL-8)
        )


    # path
    for x,y in full_path:

        pygame.draw.circle(
            screen,
            BLUE,
            (x*CELL+CELL//2,y*CELL+CELL//2),
            3
        )


    # start
    pygame.draw.rect(
        screen,
        GREEN,
        (START[0]*CELL,START[1]*CELL,CELL,CELL)
    )


    # end
    pygame.draw.rect(
        screen,
        RED,
        (END[0]*CELL,END[1]*CELL,CELL,CELL)
    )


    # bot
    if bot_index < len(full_path):

        bx,by = full_path[bot_index]

        pygame.draw.circle(
            screen,
            (0,0,0),
            (bx*CELL+CELL//2,by*CELL+CELL//2),
            10
        )


# ----------------------------------------
# LOOP
# ----------------------------------------

run=True

while run:

    clock.tick(10)

    for e in pygame.event.get():

        if e.type==pygame.QUIT:
            run=False


    # move bot
    if bot_index < len(full_path):

        pos = full_path[bot_index]

        if pos in shops:
            delivered.add(pos)

        bot_index+=1


    draw()
    pygame.display.flip()


pygame.quit()