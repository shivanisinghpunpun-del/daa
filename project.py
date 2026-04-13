import tkinter as tk
from tkinter import filedialog
import random, time, heapq
from PIL import Image, ImageTk

SIZE = 3
TILE_SIZE = 140


class Puzzle:
    def __init__(self, root, mode):
        self.root = root
        self.mode = mode
        self.tiles = list(range(1, 9)) + [0]
        self.moves = 0
        self.images = []
        self.start_time = time.time()

        self.root.configure(bg="#1f2235")

        self.frame = tk.Frame(root, bg="#1f2235")
        self.frame.pack(pady=20)

        self.canvas = tk.Canvas(self.frame,
                                width=SIZE*TILE_SIZE,
                                height=SIZE*TILE_SIZE,
                                bg="#1f2235",
                                highlightthickness=0)
        self.canvas.pack()

        # Info
        self.info = tk.Label(root, text="Moves: 0 | Time: 0s",
                             font=("Arial", 14),
                             bg="#1f2235", fg="white")
        self.info.pack(pady=10)

        # Buttons
        btn = tk.Frame(root, bg="#1f2235")
        btn.pack()

        tk.Button(btn, text="Shuffle", command=self.shuffle).grid(row=0, column=0)
        tk.Button(btn, text="Solve", command=self.solve).grid(row=0, column=1)
        tk.Button(btn, text="Number", command=self.set_number).grid(row=0, column=2)
        tk.Button(btn, text="Image", command=self.set_image).grid(row=0, column=3)
        tk.Button(btn, text="Upload", command=self.select_image).grid(row=0, column=4)

        self.draw()
        self.shuffle()

        self.canvas.bind("<Button-1>", self.click)
        self.update_timer()

    #  Draw
    def draw(self):
        self.canvas.delete("all")

        colors = ["#ff6b6b","#feca57","#48dbfb","#1dd1a1",
                  "#5f27cd","#ee5253","#10ac84","#54a0ff"]

        for i in range(9):
            val = self.tiles[i]
            x = (i % 3)*TILE_SIZE
            y = (i // 3)*TILE_SIZE

            if val != 0:
                if self.mode == "image" and self.images:
                    self.canvas.create_image(x, y, anchor='nw', image=self.images[val-1])
                else:
                    self.canvas.create_rectangle(x+5,y+5,x+TILE_SIZE-5,y+TILE_SIZE-5,
                                                 fill=colors[val-1], outline="")
                    self.canvas.create_text(x+70,y+70,text=str(val),
                                            font=("Arial",30,"bold"),fill="white")

        self.info.config(text=f"Moves: {self.moves} | Time: {int(time.time()-self.start_time)}s")

    # Animation
    def animate(self):
        self.root.update()
        time.sleep(0.05)

    #  Click move
    def click(self, event):
        col = event.x // TILE_SIZE
        row = event.y // TILE_SIZE
        index = row*3 + col

        zero = self.tiles.index(0)

        if index in self.get_neighbors(zero):
            self.tiles[zero], self.tiles[index] = self.tiles[index], self.tiles[zero]
            self.moves += 1
            self.animate()
            self.draw()
            self.check_win()

    # Shuffle
    def shuffle(self):
        random.shuffle(self.tiles)
        self.moves = 0
        self.start_time = time.time()
        self.draw()

    # Neighbors
    def get_neighbors(self, i):
        n=[]
        r,c=i//3,i%3
        if r>0:n.append(i-3)
        if r<2:n.append(i+3)
        if c>0:n.append(i-1)
        if c<2:n.append(i+1)
        return n

    #  A* Solver
    def solve(self):
        def h(state):
            return sum(abs((v-1)//3 - i//3)+abs((v-1)%3 - i%3)
                       for i,v in enumerate(state) if v!=0)

        start=tuple(self.tiles)
        goal=tuple(range(1,9))+(0,)
        pq=[(0,start,[])]
        visited=set()

        while pq:
            cost,state,path=heapq.heappop(pq)
            if state in visited: continue
            visited.add(state)

            if state==goal:
                self.animate_solution(path)
                return

            z=state.index(0)
            for n in self.get_neighbors(z):
                s=list(state)
                s[z],s[n]=s[n],s[z]
                heapq.heappush(pq,(cost+1+h(s),tuple(s),path+[n]))

    def animate_solution(self,path):
        for move in path:
            z=self.tiles.index(0)
            self.tiles[z],self.tiles[move]=self.tiles[move],self.tiles[z]
            self.moves+=1
            self.draw()
            self.root.update()
            time.sleep(0.3)

    #  Win
    def check_win(self):
        if self.tiles == list(range(1,9))+[0]:
            tk.Label(self.root,text=" You Win!",
                     font=("Arial",18),fg="green").pack()

    # Timer
    def update_timer(self):
        self.draw()
        self.root.after(1000,self.update_timer)

    # Modes
    def set_number(self):
        self.mode="number"
        self.draw()

    def set_image(self):
        self.mode="image"
        if not self.images:
            self.select_image()
        self.draw()

    def select_image(self):
        path=filedialog.askopenfilename(filetypes=[("Images","*.jpg *.png")])
        if path:
            self.load_image(path)
            self.mode="image"
            self.draw()

    def load_image(self,path):
        img=Image.open(path).resize((SIZE*TILE_SIZE,SIZE*TILE_SIZE))
        self.images=[]
        for i in range(3):
            for j in range(3):
                box=(j*TILE_SIZE,i*TILE_SIZE,(j+1)*TILE_SIZE,(i+1)*TILE_SIZE)
                self.images.append(ImageTk.PhotoImage(img.crop(box)))


# MENU
def start(mode):
    menu.destroy()
    Puzzle(root,mode)


root=tk.Tk()
root.geometry("650x720")
root.title("8 Puzzle Pro ")

menu=tk.Frame(root)
menu.pack(pady=150)

tk.Label(menu,text="Choose Puzzle Type",font=("Arial",20)).pack(pady=20)

tk.Button(menu,text="Number",width=20,height=2,
          command=lambda:start("number")).pack(pady=10)

tk.Button(menu,text="Image",width=20,height=2,
          command=lambda:start("image")).pack(pady=10)

root.mainloop()