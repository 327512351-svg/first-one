"""
新闻源配置
"""
NEWS_SOURCES = [
    {
        'name': '36氪AI',
        'base_url': 'https://36kr.com',
        'rss_url': 'https://36kr.com/feed',
        'category': 'AI',
        'enabled': True
    },
    {
        'name': '机器之心',
        'base_url': 'https://www.jiqizhixin.com',
        'rss_url': 'https://www.jiqizhixin.com/rss',
        'category': 'AI',
        'enabled': True
    },
    {
        'name': '量子位',
        'base_url': 'https://www.qbitai.com',
        'rss_url': 'https://www.qbitai.com/feed',
        'category': 'AI',
        'enabled': True
    },
    {
        'name': 'TechCrunch AI',
        'base_url': 'https://techcrunch.com',
        'rss_url': 'https://techcrunch.com/tag/artificial-intelligence/feed/',
        'category': 'AI',
        'enabled': True
    },
    {
        'name': 'The Verge AI',
        'base_url': 'https://www.theverge.com',
        'rss_url': 'https://www.theverge.com/ai-artificial-intelligence/rss/index.xml',
        'category': 'AI',
        'enabled': True
    }
]

# 示例新闻数据（用于测试和演示）
SAMPLE_NEWS = [
    {
        'title': 'OpenAI发布GPT-5：性能提升50%，支持多模态交互',
        'summary': 'OpenAI正式发布GPT-5模型，在语言理解、代码生成和推理能力方面都有显著提升。新模型支持文本、图像、音频和视频的多模态交互。',
        'source': '36氪AI',
        'url': 'https://example.com/news1',
        'category': 'AI',
        'image_url': 'https://via.placeholder.com/400x300?text=GPT-5',
        'publish_time': '2024-01-15T10:00:00'
    },
    {
        'title': '谷歌DeepMind突破：AI在数学竞赛中击败人类专家',
        'summary': 'DeepMind的最新AI系统在数学竞赛中取得了优异成绩，展示了AI在复杂推理任务上的突破性进展。',
        'source': '机器之心',
        'url': 'https://example.com/news2',
        'category': 'AI',
        'image_url': 'https://via.placeholder.com/400x300?text=DeepMind',
        'publish_time': '2024-01-14T15:30:00'
    },
    {
        'title': 'Meta发布Llama 3：开源大模型的新里程碑',
        'summary': 'Meta发布了Llama 3大语言模型，在开源AI领域树立了新的标杆，为开发者和研究者提供了强大的工具。',
        'source': '量子位',
        'url': 'https://example.com/news3',
        'category': 'AI',
        'image_url': 'https://via.placeholder.com/400x300?text=Llama3',
        'publish_time': '2024-01-13T09:20:00'
    },
    {
        'title': 'AI芯片市场爆发：英伟达市值突破2万亿美元',
        'summary': '随着AI应用的快速增长，英伟达的AI芯片需求激增，公司市值首次突破2万亿美元大关。',
        'source': 'TechCrunch AI',
        'url': 'https://example.com/news4',
        'category': 'AI',
        'image_url': 'https://via.placeholder.com/400x300?text=NVIDIA',
        'publish_time': '2024-01-12T14:00:00'
    },
    {
        'title': '中国AI公司发布首个万亿参数大模型',
        'summary': '国内AI公司成功训练出万亿参数级别的大语言模型，在多项基准测试中表现优异，标志着中国AI技术的重大突破。',
        'source': '机器之心',
        'url': 'https://example.com/news5',
        'category': 'AI',
        'image_url': 'https://via.placeholder.com/400x300?text=AI+Model',
        'publish_time': '2024-01-11T11:15:00'
    },
    {
        'title': 'AI生成视频技术突破：Runway发布Gen-3模型',
        'summary': 'Runway公司发布了Gen-3视频生成模型，能够生成高质量、连贯的视频内容，为内容创作行业带来革命性变化。',
        'source': 'The Verge AI',
        'url': 'https://example.com/news6',
        'category': 'AI',
        'image_url': 'https://via.placeholder.com/400x300?text=Video+AI',
        'publish_time': '2024-01-10T16:45:00'
    },
    {
        'title': 'AI医疗诊断准确率超过95%：新研究突破',
        'summary': '最新研究显示，AI辅助医疗诊断系统在多种疾病的诊断准确率上超过了95%，有望改善全球医疗资源分配。',
        'source': '36氪AI',
        'url': 'https://example.com/news7',
        'category': 'AI',
        'image_url': 'https://via.placeholder.com/400x300?text=AI+Health',
        'publish_time': '2024-01-09T08:30:00'
    },
    {
        'title': '自动驾驶技术新进展：Waymo在旧金山实现完全无人驾驶',
        'summary': 'Waymo的自动驾驶汽车在旧金山成功实现完全无人驾驶运营，标志着自动驾驶技术商业化的重要里程碑。',
        'source': '量子位',
        'url': 'https://example.com/news8',
        'category': 'AI',
        'image_url': 'https://via.placeholder.com/400x300?text=Autonomous',
        'publish_time': '2024-01-08T13:20:00'
    }
]

