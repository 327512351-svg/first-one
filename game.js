// 游戏配置
const COLS = 10;
const ROWS = 20;
const BLOCK_SIZE = 30;
const COLORS = [
    '#000000', // 空白
    '#00f0f0', // I - 青色
    '#0000f0', // O - 蓝色
    '#f0a000', // T - 橙色
    '#00f000', // S - 绿色
    '#f00000', // Z - 红色
    '#a000f0', // J - 紫色
    '#f0f000'  // L - 黄色
];

// 方块形状定义（相对于中心点的坐标）
const SHAPES = [
    [], // 0 - 空白
    [[0, -1], [0, 0], [0, 1], [0, 2]], // I
    [[-1, -1], [-1, 0], [0, -1], [0, 0]], // O
    [[-1, 0], [0, 0], [1, 0], [0, 1]], // T
    [[-1, 0], [0, 0], [0, 1], [1, 1]], // S
    [[-1, 1], [0, 1], [0, 0], [1, 0]], // Z
    [[-1, -1], [-1, 0], [0, 0], [1, 0]], // J
    [[1, -1], [-1, 0], [0, 0], [1, 0]]  // L
];

class Tetris {
    constructor() {
        this.canvas = document.getElementById('gameCanvas');
        this.ctx = this.canvas.getContext('2d');
        this.nextCanvas = document.getElementById('nextCanvas');
        this.nextCtx = this.nextCanvas.getContext('2d');
        
        this.board = [];
        this.currentPiece = null;
        this.nextPiece = null;
        this.score = 0;
        this.level = 1;
        this.lines = 0;
        this.dropCounter = 0;
        this.dropInterval = 1000;
        this.lastTime = 0;
        this.gameOver = false;
        this.paused = false;
        
        this.init();
    }
    
    init() {
        // 初始化游戏板
        for (let y = 0; y < ROWS; y++) {
            this.board[y] = [];
            for (let x = 0; x < COLS; x++) {
                this.board[y][x] = 0;
            }
        }
        
        // 生成第一个和下一个方块
        this.nextPiece = this.createPiece();
        this.spawnPiece();
        
        // 绑定事件
        this.bindEvents();
        
        // 更新UI
        this.updateUI();
    }
    
    createPiece() {
        const type = Math.floor(Math.random() * 7) + 1;
        return {
            type: type,
            shape: SHAPES[type],
            x: Math.floor(COLS / 2) - 1,
            y: 0
        };
    }
    
    spawnPiece() {
        this.currentPiece = this.nextPiece;
        this.nextPiece = this.createPiece();
        
        // 检查游戏是否结束
        if (this.collision(this.currentPiece.x, this.currentPiece.y, this.currentPiece.shape)) {
            this.endGame();
        }
        
        this.drawNext();
    }
    
    collision(x, y, shape) {
        for (let i = 0; i < shape.length; i++) {
            const [dx, dy] = shape[i];
            const newX = x + dx;
            const newY = y + dy;
            
            // 检查边界
            if (newX < 0 || newX >= COLS || newY >= ROWS) {
                return true;
            }
            
            // 检查与已放置方块的碰撞
            if (newY >= 0 && this.board[newY][newX] !== 0) {
                return true;
            }
        }
        return false;
    }
    
    rotate(shape) {
        // 旋转矩阵: (x, y) -> (-y, x)
        return shape.map(([x, y]) => [-y, x]);
    }
    
    movePiece(dx, dy) {
        if (this.gameOver || this.paused) return;
        
        const newX = this.currentPiece.x + dx;
        const newY = this.currentPiece.y + dy;
        
        if (!this.collision(newX, newY, this.currentPiece.shape)) {
            this.currentPiece.x = newX;
            this.currentPiece.y = newY;
            return true;
        }
        return false;
    }
    
    rotatePiece() {
        if (this.gameOver || this.paused) return;
        
        const rotated = this.rotate(this.currentPiece.shape);
        if (!this.collision(this.currentPiece.x, this.currentPiece.y, rotated)) {
            this.currentPiece.shape = rotated;
        }
    }
    
    dropPiece() {
        if (!this.movePiece(0, 1)) {
            this.placePiece();
            this.clearLines();
            this.spawnPiece();
        }
    }
    
    placePiece() {
        for (let i = 0; i < this.currentPiece.shape.length; i++) {
            const [dx, dy] = this.currentPiece.shape[i];
            const x = this.currentPiece.x + dx;
            const y = this.currentPiece.y + dy;
            
            if (y >= 0) {
                this.board[y][x] = this.currentPiece.type;
            }
        }
    }
    
    clearLines() {
        let linesCleared = 0;
        
        for (let y = ROWS - 1; y >= 0; y--) {
            if (this.board[y].every(cell => cell !== 0)) {
                // 删除这一行
                this.board.splice(y, 1);
                // 在顶部添加新行
                this.board.unshift(new Array(COLS).fill(0));
                linesCleared++;
                y++; // 重新检查这一行
            }
        }
        
        if (linesCleared > 0) {
            // 计算得分
            const points = [0, 40, 100, 300, 1200];
            this.score += points[linesCleared] * this.level;
            this.lines += linesCleared;
            
            // 每10行升一级
            this.level = Math.floor(this.lines / 10) + 1;
            this.dropInterval = Math.max(100, 1000 - (this.level - 1) * 50);
            
            this.updateUI();
        }
    }
    
    drawBlock(ctx, x, y, color) {
        ctx.fillStyle = color;
        ctx.fillRect(x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE);
        ctx.strokeStyle = '#000';
        ctx.lineWidth = 2;
        ctx.strokeRect(x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE);
    }
    
    drawBoard() {
        // 清空画布
        this.ctx.fillStyle = '#000';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
        
        // 绘制已放置的方块
        for (let y = 0; y < ROWS; y++) {
            for (let x = 0; x < COLS; x++) {
                if (this.board[y][x] !== 0) {
                    this.drawBlock(this.ctx, x, y, COLORS[this.board[y][x]]);
                }
            }
        }
        
        // 绘制当前方块
        if (this.currentPiece) {
            for (let i = 0; i < this.currentPiece.shape.length; i++) {
                const [dx, dy] = this.currentPiece.shape[i];
                const x = this.currentPiece.x + dx;
                const y = this.currentPiece.y + dy;
                
                if (y >= 0) {
                    this.drawBlock(this.ctx, x, y, COLORS[this.currentPiece.type]);
                }
            }
        }
    }
    
    drawNext() {
        // 清空下一个方块画布
        this.nextCtx.fillStyle = '#000';
        this.nextCtx.fillRect(0, 0, this.nextCanvas.width, this.nextCanvas.height);
        
        if (this.nextPiece) {
            const offsetX = 2;
            const offsetY = 2;
            
            for (let i = 0; i < this.nextPiece.shape.length; i++) {
                const [dx, dy] = this.nextPiece.shape[i];
                const x = offsetX + dx;
                const y = offsetY + dy;
                
                this.nextCtx.fillStyle = COLORS[this.nextPiece.type];
                this.nextCtx.fillRect(x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE);
                this.nextCtx.strokeStyle = '#000';
                this.nextCtx.lineWidth = 2;
                this.nextCtx.strokeRect(x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE);
            }
        }
    }
    
    update(deltaTime) {
        if (this.gameOver || this.paused) return;
        
        this.dropCounter += deltaTime;
        
        if (this.dropCounter > this.dropInterval) {
            this.dropPiece();
            this.dropCounter = 0;
        }
        
        this.drawBoard();
    }
    
    updateUI() {
        document.getElementById('score').textContent = this.score;
        document.getElementById('level').textContent = this.level;
        document.getElementById('lines').textContent = this.lines;
    }
    
    bindEvents() {
        document.addEventListener('keydown', (e) => {
            if (this.gameOver) return;
            
            switch(e.key) {
                case 'ArrowLeft':
                    e.preventDefault();
                    this.movePiece(-1, 0);
                    break;
                case 'ArrowRight':
                    e.preventDefault();
                    this.movePiece(1, 0);
                    break;
                case 'ArrowDown':
                    e.preventDefault();
                    this.dropPiece();
                    break;
                case 'ArrowUp':
                    e.preventDefault();
                    this.rotatePiece();
                    break;
                case ' ':
                    e.preventDefault();
                    this.togglePause();
                    break;
            }
            this.drawBoard();
        });
        
        document.getElementById('startBtn').addEventListener('click', () => {
            this.start();
        });
        
        document.getElementById('pauseBtn').addEventListener('click', () => {
            this.togglePause();
        });
        
        document.getElementById('restartBtn').addEventListener('click', () => {
            this.restart();
        });
    }
    
    start() {
        if (this.gameOver) {
            this.restart();
            return;
        }
        
        this.paused = false;
        document.getElementById('startBtn').disabled = true;
        document.getElementById('pauseBtn').disabled = false;
        
        const gameLoop = (time = 0) => {
            const deltaTime = time - this.lastTime;
            this.lastTime = time;
            
            this.update(deltaTime);
            
            if (!this.gameOver) {
                requestAnimationFrame(gameLoop);
            }
        };
        
        this.lastTime = performance.now();
        requestAnimationFrame(gameLoop);
    }
    
    togglePause() {
        if (this.gameOver) return;
        
        this.paused = !this.paused;
        
        if (!this.paused) {
            this.lastTime = performance.now();
            const gameLoop = (time = 0) => {
                const deltaTime = time - this.lastTime;
                this.lastTime = time;
                
                this.update(deltaTime);
                
                if (!this.gameOver && !this.paused) {
                    requestAnimationFrame(gameLoop);
                }
            };
            requestAnimationFrame(gameLoop);
        }
    }
    
    endGame() {
        this.gameOver = true;
        document.getElementById('finalScore').textContent = this.score;
        document.getElementById('gameOver').classList.remove('hidden');
        document.getElementById('startBtn').disabled = false;
        document.getElementById('pauseBtn').disabled = true;
    }
    
    restart() {
        this.board = [];
        this.score = 0;
        this.level = 1;
        this.lines = 0;
        this.dropCounter = 0;
        this.dropInterval = 1000;
        this.gameOver = false;
        this.paused = false;
        
        for (let y = 0; y < ROWS; y++) {
            this.board[y] = [];
            for (let x = 0; x < COLS; x++) {
                this.board[y][x] = 0;
            }
        }
        
        this.nextPiece = this.createPiece();
        this.spawnPiece();
        this.updateUI();
        this.drawBoard();
        
        document.getElementById('gameOver').classList.add('hidden');
        document.getElementById('startBtn').disabled = false;
        document.getElementById('pauseBtn').disabled = true;
    }
}

// 初始化游戏
const game = new Tetris();
game.drawBoard();

