import random
import sys
from collections import deque


class Maze:
    """迷宫类：生成、保存、求解迷宫"""

    def __init__(self, width, height):
        # 迷宫尺寸（必须为奇数，保证有墙壁和通道交替）
        self.width = width if width % 2 == 1 else width + 1
        self.height = height if height % 2 == 1 else height + 1
        self.grid = [[1] * self.width for _ in range(self.height)]  # 1=墙, 0=路
        self.start = (1, 1)
        self.end = (self.height - 2, self.width - 2)

    # ==================== 生成迷宫 ====================

    def generate(self, seed=None):
        """使用递归回溯算法（DFS）生成迷宫"""
        if seed is not None:
            random.seed(seed)
        else:
            random.seed()

        self.grid = [[1] * self.width for _ in range(self.height)]
        self.grid[1][1] = 0  # 起点（终点会在 DFS 中自然打通）

        stack = [(1, 1)]
        directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]

        while stack:
            r, c = stack[-1]
            random.shuffle(directions)
            carved = False
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if (
                    1 <= nr < self.height - 1
                    and 1 <= nc < self.width - 1
                    and self.grid[nr][nc] == 1
                ):
                    self.grid[r + dr // 2][c + dc // 2] = 0
                    self.grid[nr][nc] = 0
                    stack.append((nr, nc))
                    carved = True
                    break
            if not carved:
                stack.pop()

        return self

    # ==================== 显示迷宫 ====================

    def display(self, path=None):
        """在终端显示迷宫，可选高亮路径"""
        path_set = set(path) if path else set()
        for r in range(self.height):
            row = ""
            for c in range(self.width):
                if (r, c) == self.start:
                    row += "S "
                elif (r, c) == self.end:
                    row += "E "
                elif (r, c) in path_set:
                    row += "• "
                elif self.grid[r][c] == 1:
                    row += "█ "
                else:
                    row += "  "
            print(row)

    # ==================== 保存迷宫 ====================

    def save_txt(self, filepath):
        """保存迷宫到文本文件"""
        with open(filepath, "w", encoding="utf-8") as f:
            for r in range(self.height):
                for c in range(self.width):
                    if (r, c) == self.start:
                        f.write("S")
                    elif (r, c) == self.end:
                        f.write("E")
                    elif self.grid[r][c] == 1:
                        f.write("#")
                    else:
                        f.write(" ")
                f.write("\n")
        print(f"迷宫已保存到: {filepath}")

    @classmethod
    def load_txt(cls, filepath):
        """从文本文件加载迷宫"""
        with open(filepath, "r", encoding="utf-8") as f:
            lines = [line.rstrip("\n") for line in f if line.strip()]

        height = len(lines)
        width = max(len(line) for line in lines) if lines else 0
        maze = cls(width, height)
        maze.grid = [[1] * width for _ in range(height)]

        for r, line in enumerate(lines):
            for c, ch in enumerate(line):
                if ch in (" ", "0"):
                    maze.grid[r][c] = 0
                elif ch == "S":
                    maze.grid[r][c] = 0
                    maze.start = (r, c)
                elif ch == "E":
                    maze.grid[r][c] = 0
                    maze.end = (r, c)
        return maze

    def save_png(self, filepath, scale=10, path=None):
        """保存迷宫为PNG图片（需要Pillow库）"""
        try:
            from PIL import Image
        except ImportError:
            print("需要安装 Pillow 库: pip install Pillow")
            return

        path_set = set(path) if path else set()
        h_px = self.height * scale
        w_px = self.width * scale
        img = Image.new("RGB", (w_px, h_px), (0, 0, 0))
        pixels = img.load()

        for r in range(self.height):
            for c in range(self.width):
                color = (0, 0, 0)  # 墙：黑
                if self.grid[r][c] == 0:
                    color = (255, 255, 255)  # 路：白
                if (r, c) == self.start:
                    color = (0, 200, 0)  # 起点：绿
                elif (r, c) == self.end:
                    color = (200, 0, 0)  # 终点：红
                elif (r, c) in path_set:
                    color = (0, 120, 255)  # 路径：蓝

                for dy in range(scale):
                    for dx in range(scale):
                        pixels[c * scale + dx, r * scale + dy] = color

        img.save(filepath)
        print(f"迷宫图片已保存到: {filepath}")

    # ==================== 求解迷宫 ====================

    def solve(self):
        """BFS 广度优先搜索，返回最短路径"""
        queue = deque([self.start])
        visited = {self.start: None}
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        while queue:
            r, c = queue.popleft()
            if (r, c) == self.end:
                return self._reconstruct_path(visited)

            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < self.height
                    and 0 <= nc < self.width
                    and self.grid[nr][nc] == 0
                    and (nr, nc) not in visited
                ):
                    visited[(nr, nc)] = (r, c)
                    queue.append((nr, nc))

        return None  # 无解

    def _reconstruct_path(self, visited):
        path = []
        cur = self.end
        while cur is not None:
            path.append(cur)
            cur = visited[cur]
        path.reverse()
        return path


# ==================== 命令行入口 ====================

def main():
    import argparse

    parser = argparse.ArgumentParser(description="迷宫生成与求解工具")
    parser.add_argument("--width", type=int, default=31, help="迷宫宽度（奇数，默认31）")
    parser.add_argument("--height", type=int, default=21, help="迷宫高度（奇数，默认21）")
    parser.add_argument("--seed", type=int, default=None, help="随机种子（相同种子生成相同迷宫）")
    parser.add_argument("--save", type=str, default=None, help="保存迷宫到文本文件")
    parser.add_argument("--png", type=str, default=None, help="保存迷宫为PNG图片")
    parser.add_argument("--load", type=str, default=None, help="从文件加载迷宫并求解")
    parser.add_argument("--no-solve", action="store_true", help="不求解迷宫")
    parser.add_argument("--no-display", action="store_true", help="不显示迷宫")
    args = parser.parse_args()

    # 加载或生成迷宫
    if args.load:
        print(f"从文件加载迷宫: {args.load}")
        maze = Maze.load_txt(args.load)
    else:
        print(f"生成 {args.width}x{args.height} 迷宫...")
        maze = Maze(args.width, args.height)
        maze.generate(args.seed)

    # 求解
    path = None
    if not args.no_solve:
        print("正在求解 ...")
        path = maze.solve()
        if path:
            print(f"找到路径！共 {len(path)} 步")
        else:
            print("未找到路径！")

    # 显示
    if not args.no_display:
        maze.display(path)

    # 保存
    if args.save:
        maze.save_txt(args.save)
    if args.png:
        maze.save_png(args.png, path=path)


if __name__ == "__main__":
    main()
