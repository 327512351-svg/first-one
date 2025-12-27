/**
 * 虚拟形象渲染引擎
 */
class AvatarRenderer {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        if (!this.canvas) {
            throw new Error(`Canvas element with id "${canvasId}" not found`);
        }
        this.ctx = this.canvas.getContext('2d');
        this.gender = 'female'; // 默认女性
        this.clothingImage = null;
        this.baseImage = null;
        
        // 设置画布大小
        this.canvas.width = 400;
        this.canvas.height = 600;
        
        // 初始化基础形象
        this.initBaseAvatar();
    }
    
    /**
     * 初始化基础虚拟形象
     */
    initBaseAvatar() {
        this.drawBaseAvatar();
    }
    
    /**
     * 设置性别
     */
    setGender(gender) {
        this.gender = gender;
        this.drawBaseAvatar();
        if (this.clothingImage) {
            this.drawClothing();
        }
    }
    
    /**
     * 绘制基础虚拟形象（动漫风格）
     */
    drawBaseAvatar() {
        const ctx = this.ctx;
        const width = this.canvas.width;
        const height = this.canvas.height;
        
        // 清空画布
        ctx.clearRect(0, 0, width, height);
        
        // 设置背景渐变
        const gradient = ctx.createLinearGradient(0, 0, 0, height);
        gradient.addColorStop(0, '#f8f9fa');
        gradient.addColorStop(1, '#e9ecef');
        ctx.fillStyle = gradient;
        ctx.fillRect(0, 0, width, height);
        
        const centerX = width / 2;
        const scale = width / 400; // 缩放因子
        
        // 绘制顺序：身体 -> 头部 -> 头发 -> 面部
        this.drawBody(ctx, centerX, scale);
        this.drawHead(ctx, centerX, scale);
        this.drawHair(ctx, centerX, scale);
        this.drawFace(ctx, centerX, scale);
    }
    
    /**
     * 绘制身体（改进的人体比例）
     */
    drawBody(ctx, centerX, scale) {
        const height = this.canvas.height;
        const skinColor = '#FFDBAC';
        const shadowColor = '#E8C99B';
        
        // 脖子
        ctx.fillStyle = skinColor;
        ctx.beginPath();
        ctx.ellipse(centerX, height * 0.28, 25 * scale, 35 * scale, 0, 0, Math.PI * 2);
        ctx.fill();
        
        // 添加阴影
        ctx.fillStyle = shadowColor;
        ctx.globalAlpha = 0.3;
        ctx.beginPath();
        ctx.ellipse(centerX + 5 * scale, height * 0.28, 25 * scale, 35 * scale, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.globalAlpha = 1.0;
        
        // 躯干（上半身）
        ctx.fillStyle = skinColor;
        ctx.beginPath();
        // 肩膀
        ctx.moveTo(centerX - 50 * scale, height * 0.32);
        // 胸部曲线
        ctx.quadraticCurveTo(centerX - 45 * scale, height * 0.40, centerX - 40 * scale, height * 0.45);
        // 腰部
        ctx.lineTo(centerX - 35 * scale, height * 0.55);
        // 臀部
        ctx.quadraticCurveTo(centerX - 30 * scale, height * 0.60, centerX, height * 0.62);
        // 另一侧
        ctx.quadraticCurveTo(centerX + 30 * scale, height * 0.60, centerX + 35 * scale, height * 0.55);
        ctx.lineTo(centerX + 40 * scale, height * 0.45);
        ctx.quadraticCurveTo(centerX + 45 * scale, height * 0.40, centerX + 50 * scale, height * 0.32);
        ctx.closePath();
        ctx.fill();
        
        // 手臂（左）
        ctx.beginPath();
        ctx.ellipse(centerX - 60 * scale, height * 0.42, 18 * scale, 80 * scale, -0.4, 0, Math.PI * 2);
        ctx.fill();
        
        // 手臂（右）
        ctx.beginPath();
        ctx.ellipse(centerX + 60 * scale, height * 0.42, 18 * scale, 80 * scale, 0.4, 0, Math.PI * 2);
        ctx.fill();
        
        // 手部（左）
        ctx.beginPath();
        ctx.arc(centerX - 75 * scale, height * 0.52, 12 * scale, 0, Math.PI * 2);
        ctx.fill();
        
        // 手部（右）
        ctx.beginPath();
        ctx.arc(centerX + 75 * scale, height * 0.52, 12 * scale, 0, Math.PI * 2);
        ctx.fill();
        
        // 腿部（左）
        ctx.beginPath();
        ctx.ellipse(centerX - 20 * scale, height * 0.75, 22 * scale, 100 * scale, 0, 0, Math.PI * 2);
        ctx.fill();
        
        // 腿部（右）
        ctx.beginPath();
        ctx.ellipse(centerX + 20 * scale, height * 0.75, 22 * scale, 100 * scale, 0, 0, Math.PI * 2);
        ctx.fill();
        
        // 脚部（左）
        ctx.beginPath();
        ctx.ellipse(centerX - 20 * scale, height * 0.92, 25 * scale, 15 * scale, 0, 0, Math.PI * 2);
        ctx.fill();
        
        // 脚部（右）
        ctx.beginPath();
        ctx.ellipse(centerX + 20 * scale, height * 0.92, 25 * scale, 15 * scale, 0, 0, Math.PI * 2);
        ctx.fill();
    }
    
    /**
     * 绘制头部（改进的比例和形状）
     */
    drawHead(ctx, centerX, scale) {
        const height = this.canvas.height;
        const headY = height * 0.18;
        const headWidth = 80 * scale;
        const headHeight = 100 * scale;
        
        // 头部（椭圆形，更符合动漫风格）
        ctx.fillStyle = '#FFDBAC';
        ctx.beginPath();
        ctx.ellipse(centerX, headY, headWidth, headHeight, 0, 0, Math.PI * 2);
        ctx.fill();
        
        // 头部高光
        ctx.fillStyle = 'rgba(255, 255, 255, 0.3)';
        ctx.beginPath();
        ctx.ellipse(centerX - 15 * scale, headY - 20 * scale, 30 * scale, 40 * scale, 0, 0, Math.PI * 2);
        ctx.fill();
        
        // 头部轮廓
        ctx.strokeStyle = '#D4A574';
        ctx.lineWidth = 2 * scale;
        ctx.beginPath();
        ctx.ellipse(centerX, headY, headWidth, headHeight, 0, 0, Math.PI * 2);
        ctx.stroke();
    }
    
    /**
     * 绘制头发（根据性别，更美观的设计）
     */
    drawHair(ctx, centerX, scale) {
        const height = this.canvas.height;
        const headY = height * 0.18;
        const headWidth = 80 * scale;
        const headHeight = 100 * scale;
        
        ctx.fillStyle = this.gender === 'male' ? '#2C2C2C' : '#8B4513';
        ctx.strokeStyle = this.gender === 'male' ? '#1A1A1A' : '#654321';
        ctx.lineWidth = 2 * scale;
        
        if (this.gender === 'male') {
            // 男性短发 - 更现代的设计
            ctx.beginPath();
            // 顶部
            ctx.moveTo(centerX - headWidth * 0.8, headY - headHeight * 0.6);
            ctx.quadraticCurveTo(centerX, headY - headHeight * 0.8, centerX + headWidth * 0.8, headY - headHeight * 0.6);
            // 右侧
            ctx.lineTo(centerX + headWidth * 0.9, headY - headHeight * 0.2);
            // 底部
            ctx.quadraticCurveTo(centerX + headWidth * 0.7, headY + headHeight * 0.1, centerX + headWidth * 0.5, headY + headHeight * 0.15);
            // 左侧
            ctx.quadraticCurveTo(centerX - headWidth * 0.5, headY + headHeight * 0.15, centerX - headWidth * 0.7, headY + headHeight * 0.1);
            ctx.lineTo(centerX - headWidth * 0.9, headY - headHeight * 0.2);
            ctx.closePath();
            ctx.fill();
            ctx.stroke();
            
            // 刘海
            for (let i = -1; i <= 1; i++) {
                ctx.beginPath();
                ctx.arc(centerX + i * headWidth * 0.25, headY - headHeight * 0.3, headWidth * 0.15, 0, Math.PI * 2);
                ctx.fill();
            }
        } else {
            // 女性长发 - 更优雅的设计
            ctx.beginPath();
            // 顶部
            ctx.moveTo(centerX - headWidth * 0.9, headY - headHeight * 0.5);
            ctx.quadraticCurveTo(centerX, headY - headHeight * 0.7, centerX + headWidth * 0.9, headY - headHeight * 0.5);
            // 右侧
            ctx.lineTo(centerX + headWidth * 0.95, headY);
            // 右侧长发下垂
            ctx.quadraticCurveTo(centerX + headWidth * 0.8, headY + headHeight * 0.8, centerX + headWidth * 0.6, headY + headHeight * 1.2);
            ctx.quadraticCurveTo(centerX + headWidth * 0.4, headY + headHeight * 1.0, centerX + headWidth * 0.3, headY + headHeight * 0.6);
            // 底部
            ctx.quadraticCurveTo(centerX, headY + headHeight * 0.2, centerX - headWidth * 0.3, headY + headHeight * 0.6);
            // 左侧长发下垂
            ctx.quadraticCurveTo(centerX - headWidth * 0.4, headY + headHeight * 1.0, centerX - headWidth * 0.6, headY + headHeight * 1.2);
            ctx.quadraticCurveTo(centerX - headWidth * 0.8, headY + headHeight * 0.8, centerX - headWidth * 0.95, headY);
            ctx.closePath();
            ctx.fill();
            ctx.stroke();
            
            // 发丝细节
            ctx.strokeStyle = this.gender === 'male' ? '#1A1A1A' : '#654321';
            ctx.lineWidth = 1 * scale;
            for (let i = -2; i <= 2; i++) {
                ctx.beginPath();
                ctx.moveTo(centerX + i * headWidth * 0.2, headY - headHeight * 0.4);
                ctx.quadraticCurveTo(
                    centerX + i * headWidth * 0.25, headY - headHeight * 0.2,
                    centerX + i * headWidth * 0.3, headY
                );
                ctx.stroke();
            }
        }
    }
    
    /**
     * 绘制面部特征（更可爱的动漫风格）
     */
    drawFace(ctx, centerX, scale) {
        const height = this.canvas.height;
        const headY = height * 0.18;
        const headWidth = 80 * scale;
        const headHeight = 100 * scale;
        
        // 眼睛（大而可爱）
        const eyeY = headY - 10 * scale;
        const eyeSpacing = headWidth * 0.35;
        
        // 左眼
        ctx.fillStyle = '#FFFFFF';
        ctx.beginPath();
        ctx.ellipse(centerX - eyeSpacing, eyeY, 18 * scale, 22 * scale, 0, 0, Math.PI * 2);
        ctx.fill();
        
        // 右眼
        ctx.beginPath();
        ctx.ellipse(centerX + eyeSpacing, eyeY, 18 * scale, 22 * scale, 0, 0, Math.PI * 2);
        ctx.fill();
        
        // 眼珠（左）
        ctx.fillStyle = '#4A4A4A';
        ctx.beginPath();
        ctx.arc(centerX - eyeSpacing, eyeY, 12 * scale, 0, Math.PI * 2);
        ctx.fill();
        
        // 眼珠（右）
        ctx.beginPath();
        ctx.arc(centerX + eyeSpacing, eyeY, 12 * scale, 0, Math.PI * 2);
        ctx.fill();
        
        // 高光（左）
        ctx.fillStyle = '#FFFFFF';
        ctx.beginPath();
        ctx.arc(centerX - eyeSpacing - 4 * scale, eyeY - 4 * scale, 4 * scale, 0, Math.PI * 2);
        ctx.fill();
        
        // 高光（右）
        ctx.beginPath();
        ctx.arc(centerX + eyeSpacing - 4 * scale, eyeY - 4 * scale, 4 * scale, 0, Math.PI * 2);
        ctx.fill();
        
        // 眉毛（左）
        ctx.strokeStyle = '#4A4A4A';
        ctx.lineWidth = 3 * scale;
        ctx.beginPath();
        ctx.moveTo(centerX - eyeSpacing - 15 * scale, eyeY - 25 * scale);
        ctx.quadraticCurveTo(centerX - eyeSpacing, eyeY - 30 * scale, centerX - eyeSpacing + 15 * scale, eyeY - 25 * scale);
        ctx.stroke();
        
        // 眉毛（右）
        ctx.beginPath();
        ctx.moveTo(centerX + eyeSpacing - 15 * scale, eyeY - 25 * scale);
        ctx.quadraticCurveTo(centerX + eyeSpacing, eyeY - 30 * scale, centerX + eyeSpacing + 15 * scale, eyeY - 25 * scale);
        ctx.stroke();
        
        // 鼻子（小巧）
        ctx.fillStyle = '#E8C99B';
        ctx.beginPath();
        ctx.arc(centerX, headY + 15 * scale, 4 * scale, 0, Math.PI * 2);
        ctx.fill();
        
        // 嘴巴（微笑）
        ctx.strokeStyle = '#D48484';
        ctx.fillStyle = '#D48484';
        ctx.lineWidth = 2 * scale;
        ctx.beginPath();
        ctx.arc(centerX, headY + 35 * scale, 12 * scale, 0, Math.PI);
        ctx.stroke();
        
        // 脸颊红晕（女性）
        if (this.gender === 'female') {
            ctx.fillStyle = 'rgba(255, 192, 203, 0.4)';
            ctx.beginPath();
            ctx.arc(centerX - headWidth * 0.5, headY + 20 * scale, 15 * scale, 0, Math.PI * 2);
            ctx.fill();
            ctx.beginPath();
            ctx.arc(centerX + headWidth * 0.5, headY + 20 * scale, 15 * scale, 0, Math.PI * 2);
            ctx.fill();
        }
    }
    
    /**
     * 加载并绘制服装图片
     */
    async loadClothing(imageUrl) {
        return new Promise((resolve, reject) => {
            const img = new Image();
            img.crossOrigin = 'anonymous';
            img.onload = () => {
                this.clothingImage = img;
                this.drawClothing();
                resolve();
            };
            img.onerror = (error) => {
                console.error('加载服装图片失败:', error);
                reject(error);
            };
            img.src = imageUrl;
        });
    }
    
    /**
     * 绘制服装
     */
    drawClothing() {
        if (!this.clothingImage) {
            return;
        }
        
        // 先重绘基础形象
        this.drawBaseAvatar();
        
        // 绘制服装图片（覆盖在身体上）
        const ctx = this.ctx;
        const width = this.canvas.width;
        const height = this.canvas.height;
        
        // 计算服装显示位置和大小
        const clothingX = width * 0.1;
        const clothingY = height * 0.25;
        const clothingWidth = width * 0.8;
        const clothingHeight = height * 0.65;
        
        ctx.drawImage(
            this.clothingImage,
            clothingX,
            clothingY,
            clothingWidth,
            clothingHeight
        );
    }
    
    /**
     * 清除服装
     */
    clearClothing() {
        this.clothingImage = null;
        this.drawBaseAvatar();
    }
    
    /**
     * 导出图片
     */
    exportImage() {
        return this.canvas.toDataURL('image/png');
    }
}

