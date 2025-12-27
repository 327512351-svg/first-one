/**
 * 主应用逻辑
 */
class FashionGuideApp {
    constructor() {
        this.avatarRenderer = null;
        this.currentGender = null;
        this.currentWeather = null;
        this.currentRecommendation = null;
        this.init();
    }
    
    init() {
        // 初始化虚拟形象渲染器
        try {
            this.avatarRenderer = new AvatarRenderer('avatar-canvas');
        } catch (error) {
            console.error('初始化虚拟形象失败:', error);
        }
        
        // 绑定事件
        this.bindEvents();
    }
    
    bindEvents() {
        // 性别选择
        const genderButtons = document.querySelectorAll('.gender-btn');
        genderButtons.forEach(btn => {
            btn.addEventListener('click', (e) => {
                const gender = e.target.dataset.gender;
                this.selectGender(gender);
            });
        });
        
        // 获取推荐按钮
        const getRecommendBtn = document.getElementById('get-recommend-btn');
        if (getRecommendBtn) {
            getRecommendBtn.addEventListener('click', () => {
                this.getRecommendation();
            });
        }
    }
    
    selectGender(gender) {
        this.currentGender = gender;
        
        // 更新按钮状态
        document.querySelectorAll('.gender-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-gender="${gender}"]`).classList.add('active');
        
        // 更新虚拟形象
        if (this.avatarRenderer) {
            this.avatarRenderer.setGender(gender);
        }
        
        // 显示推荐区域
        document.getElementById('recommendation-section').style.display = 'block';
    }
    
    async getRecommendation() {
        if (!this.currentGender) {
            alert('请先选择性别');
            return;
        }
        
        // 显示加载状态
        this.showLoading(true);
        
        try {
            // 获取位置
            const position = await this.getCurrentPosition();
            
            // 获取天气
            const weather = await this.fetchWeather(position.lat, position.lon);
            this.currentWeather = weather;
            
            // 显示天气信息
            this.displayWeather(weather);
            
            // 获取推荐
            const recommendation = await this.fetchRecommendation(this.currentGender, weather);
            this.currentRecommendation = recommendation;
            
            // 显示推荐
            this.displayRecommendation(recommendation);
            
            // 生成并显示服装图片
            await this.generateAndDisplayClothing(recommendation, weather);
            
        } catch (error) {
            console.error('获取推荐失败:', error);
            this.showError(error.message || '获取推荐失败，请稍后重试');
        } finally {
            this.showLoading(false);
        }
    }
    
    getCurrentPosition() {
        return new Promise((resolve, reject) => {
            if (!navigator.geolocation) {
                reject(new Error('浏览器不支持地理位置定位'));
                return;
            }
            
            navigator.geolocation.getCurrentPosition(
                (position) => {
                    resolve({
                        lat: position.coords.latitude,
                        lon: position.coords.longitude
                    });
                },
                (error) => {
                    reject(new Error('获取位置失败: ' + error.message));
                },
                {
                    enableHighAccuracy: true,
                    timeout: 10000,
                    maximumAge: 0
                }
            );
        });
    }
    
    async fetchWeather(lat, lon) {
        const response = await fetch('/api/weather', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ lat, lon })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || '获取天气失败');
        }
        
        return await response.json();
    }
    
    async fetchRecommendation(gender, weather) {
        const response = await fetch('/api/recommend', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ gender, weather })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || '获取推荐失败');
        }
        
        return await response.json();
    }
    
    async generateAndDisplayClothing(recommendation, weather) {
        try {
            // 提取服装项目
            const clothingItems = recommendation.outfit;
            
            // 调用AI生成图片
            const response = await fetch('/api/generate-clothing', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    gender: this.currentGender,
                    clothing_items: clothingItems,
                    weather_condition: weather.text
                })
            });
            
            if (!response.ok) {
                throw new Error('生成服装图片失败');
            }
            
            const data = await response.json();
            
            // 加载并显示服装图片
            if (this.avatarRenderer && data.image_url) {
                try {
                    await this.avatarRenderer.loadClothing(data.image_url);
                } catch (error) {
                    console.warn('加载服装图片失败，将显示推荐信息:', error);
                }
            }
            
        } catch (error) {
            console.error('生成服装图片失败:', error);
            // 即使生成失败，也显示推荐信息
        }
    }
    
    displayWeather(weather) {
        const weatherEl = document.getElementById('weather-info');
        if (weatherEl) {
            weatherEl.innerHTML = `
                <div class="weather-card">
                    <h3>${weather.city}</h3>
                    <div class="weather-temp">${weather.temp}°C</div>
                    <div class="weather-condition">${weather.text}</div>
                    <div class="weather-details">
                        <span>体感: ${weather.feelsLike}°C</span>
                        <span>湿度: ${weather.humidity}%</span>
                        <span>风速: ${weather.windSpeed}km/h</span>
                    </div>
                </div>
            `;
        }
    }
    
    displayRecommendation(recommendation) {
        const recommendEl = document.getElementById('recommendation-info');
        if (recommendEl) {
            const outfit = recommendation.outfit;
            recommendEl.innerHTML = `
                <div class="recommendation-card">
                    <h3>今日穿搭推荐</h3>
                    <p class="recommendation-desc">${recommendation.description}</p>
                    <div class="outfit-details">
                        ${outfit.top ? `<div class="outfit-item"><strong>上衣:</strong> ${outfit.top}</div>` : ''}
                        ${outfit.bottom ? `<div class="outfit-item"><strong>下装:</strong> ${outfit.bottom}</div>` : ''}
                        ${outfit.outerwear ? `<div class="outfit-item"><strong>外套:</strong> ${outfit.outerwear}</div>` : ''}
                        ${outfit.shoes ? `<div class="outfit-item"><strong>鞋子:</strong> ${outfit.shoes}</div>` : ''}
                        ${outfit.accessories && outfit.accessories.length > 0 ? 
                            `<div class="outfit-item"><strong>配饰:</strong> ${outfit.accessories.join(', ')}</div>` : ''}
                    </div>
                </div>
            `;
        }
    }
    
    showLoading(show) {
        const loadingEl = document.getElementById('loading');
        if (loadingEl) {
            loadingEl.style.display = show ? 'block' : 'none';
        }
        
        const getRecommendBtn = document.getElementById('get-recommend-btn');
        if (getRecommendBtn) {
            getRecommendBtn.disabled = show;
            getRecommendBtn.textContent = show ? '获取中...' : '获取穿搭推荐';
        }
    }
    
    showError(message) {
        const errorEl = document.getElementById('error-message');
        if (errorEl) {
            errorEl.textContent = message;
            errorEl.style.display = 'block';
            setTimeout(() => {
                errorEl.style.display = 'none';
            }, 5000);
        } else {
            alert(message);
        }
    }
}

// 页面加载完成后初始化应用
document.addEventListener('DOMContentLoaded', () => {
    window.app = new FashionGuideApp();
});

