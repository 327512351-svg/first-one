// 前端交互逻辑
let currentPage = 1;
let isLoading = false;
let hasMore = true;
let filters = {
    category: '',
    source: '',
    is_hot: '',
    keyword: ''
};

// DOM元素
const newsGrid = document.getElementById('newsGrid');
const loadMoreBtn = document.getElementById('loadMoreBtn');
const loading = document.getElementById('loading');
const filterBtn = document.getElementById('filterBtn');
const filterPanel = document.getElementById('filterPanel');
const categoryFilter = document.getElementById('categoryFilter');
const sourceFilter = document.getElementById('sourceFilter');
const hotFilter = document.getElementById('hotFilter');
const keywordFilter = document.getElementById('keywordFilter');
const applyFilterBtn = document.getElementById('applyFilter');
const resetFilterBtn = document.getElementById('resetFilter');

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    initFilters();
    loadNews();
    setupEventListeners();
});

// 初始化筛选器选项
async function initFilters() {
    try {
        // 加载分类
        const categoriesRes = await fetch('/api/categories');
        const categoriesData = await categoriesRes.json();
        categoriesData.categories.forEach(cat => {
            const option = document.createElement('option');
            option.value = cat;
            option.textContent = cat;
            categoryFilter.appendChild(option);
        });

        // 加载来源
        const sourcesRes = await fetch('/api/sources');
        const sourcesData = await sourcesRes.json();
        sourcesData.sources.forEach(src => {
            const option = document.createElement('option');
            option.value = src;
            option.textContent = src;
            sourceFilter.appendChild(option);
        });
    } catch (error) {
        console.error('加载筛选选项失败:', error);
    }
}

// 设置事件监听器
function setupEventListeners() {
    // 筛选面板切换
    filterBtn.addEventListener('click', () => {
        filterPanel.classList.toggle('active');
    });

    // 应用筛选
    applyFilterBtn.addEventListener('click', () => {
        applyFilters();
    });

    // 重置筛选
    resetFilterBtn.addEventListener('click', () => {
        resetFilters();
    });

    // 加载更多
    loadMoreBtn.addEventListener('click', () => {
        if (!isLoading && hasMore) {
            loadNews();
        }
    });

    // 关键词搜索（回车）
    keywordFilter.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            applyFilters();
        }
    });

    // 无限滚动
    window.addEventListener('scroll', () => {
        if (isLoading || !hasMore) return;
        
        const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
        const windowHeight = window.innerHeight;
        const documentHeight = document.documentElement.scrollHeight;
        
        if (scrollTop + windowHeight >= documentHeight - 200) {
            loadNews();
        }
    });
}

// 应用筛选
function applyFilters() {
    filters = {
        category: categoryFilter.value,
        source: sourceFilter.value,
        is_hot: hotFilter.value,
        keyword: keywordFilter.value.trim()
    };
    
    currentPage = 1;
    hasMore = true;
    newsGrid.innerHTML = '';
    filterPanel.classList.remove('active');
    loadNews();
}

// 重置筛选
function resetFilters() {
    categoryFilter.value = '';
    sourceFilter.value = '';
    hotFilter.value = '';
    keywordFilter.value = '';
    applyFilters();
}

// 加载新闻
async function loadNews() {
    if (isLoading || !hasMore) return;
    
    isLoading = true;
    loading.classList.add('active');
    loadMoreBtn.disabled = true;
    
    try {
        const params = new URLSearchParams({
            page: currentPage,
            ...Object.fromEntries(Object.entries(filters).filter(([_, v]) => v))
        });
        
        const response = await fetch(`/api/news?${params}`);
        const data = await response.json();
        
        if (data.items && data.items.length > 0) {
            renderNews(data.items);
            currentPage++;
            hasMore = currentPage <= data.pages;
        } else {
            hasMore = false;
            if (currentPage === 1) {
                showEmptyState();
            }
        }
    } catch (error) {
        console.error('加载新闻失败:', error);
        showError('加载失败，请稍后重试');
    } finally {
        isLoading = false;
        loading.classList.remove('active');
        loadMoreBtn.disabled = false;
        if (!hasMore) {
            loadMoreBtn.style.display = 'none';
        }
    }
}

// 渲染新闻卡片
function renderNews(newsList) {
    newsList.forEach(news => {
        const card = createNewsCard(news);
        newsGrid.appendChild(card);
    });
}

// 创建新闻卡片
function createNewsCard(news) {
    const card = document.createElement('div');
    card.className = `news-card ${news.is_hot ? 'hot' : ''}`;
    
    const imageUrl = news.image_url || 'https://via.placeholder.com/400x300?text=AI+News';
    const summary = news.summary || '暂无摘要';
    const publishTime = news.publish_time ? formatDate(news.publish_time) : '';
    
    card.innerHTML = `
        <img src="${imageUrl}" alt="${news.title}" class="news-image" 
             onerror="this.src='https://via.placeholder.com/400x300?text=AI+News'">
        <div class="news-content">
            <h3 class="news-title">${escapeHtml(news.title)}</h3>
            <p class="news-summary">${escapeHtml(summary)}</p>
            <div class="news-meta">
                <span class="news-source">${escapeHtml(news.source)}</span>
                <div class="news-stats">
                    <span class="news-stat">
                        👁 ${news.views || 0}
                    </span>
                    <span class="news-stat" onclick="likeNews(${news.id}, event)">
                        ❤️ ${news.likes || 0}
                    </span>
                </div>
            </div>
        </div>
    `;
    
    // 点击卡片查看详情（跳转到本站详情页）
    card.addEventListener('click', () => {
        window.location.href = `/news/${news.id}`;
    });
    
    return card;
}

// 点赞新闻
async function likeNews(newsId, event) {
    event.stopPropagation();
    
    try {
        const response = await fetch(`/api/news/${newsId}/like`, {
            method: 'POST'
        });
        const data = await response.json();
        
        // 更新点赞数
        const statElement = event.target.closest('.news-stat');
        if (statElement) {
            statElement.innerHTML = `❤️ ${data.likes}`;
        }
    } catch (error) {
        console.error('点赞失败:', error);
    }
}

// 格式化日期
function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diff = now - date;
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));
    
    if (days === 0) {
        const hours = Math.floor(diff / (1000 * 60 * 60));
        if (hours === 0) {
            const minutes = Math.floor(diff / (1000 * 60));
            return minutes <= 0 ? '刚刚' : `${minutes}分钟前`;
        }
        return `${hours}小时前`;
    } else if (days < 7) {
        return `${days}天前`;
    } else {
        return date.toLocaleDateString('zh-CN');
    }
}

// HTML转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 显示空状态
function showEmptyState() {
    newsGrid.innerHTML = `
        <div class="empty-state" style="grid-column: 1 / -1;">
            <div class="empty-state-icon">📰</div>
            <div class="empty-state-text">暂无新闻</div>
        </div>
    `;
}

// 显示错误
function showError(message) {
    newsGrid.innerHTML = `
        <div class="empty-state" style="grid-column: 1 / -1;">
            <div class="empty-state-icon">⚠️</div>
            <div class="empty-state-text">${message}</div>
        </div>
    `;
}

