"""
主题研报SQL工具测试脚本
测试数据库连接、表创建和基本CRUD操作
"""
import os
import sys
import json

# 添加 harness 路径
harness_path = os.path.join(os.path.dirname(__file__), 'packages', 'harness')
if harness_path not in sys.path:
    sys.path.insert(0, harness_path)

# 读取环境变量
from dotenv import load_dotenv
load_dotenv()

from deerflow.community.topic_research_tools.tools import (
    save_research_data,
    batch_save_research_data,
    organize_research_data,
    analyze_research_data,
    generate_document,
    query_research_data,
    get_research_stats,
    get_unprocessed_data,
    list_all_topics,
    get_full_content,
    _init_db
)

def test_init():
    """测试数据库初始化"""
    print("=" * 60)
    print("测试 1: 数据库初始化")
    print("=" * 60)
    try:
        _init_db()
        print("✅ 数据库初始化成功")
        return True
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        return False

def test_save_data():
    """测试保存数据"""
    print("\n" + "=" * 60)
    print("测试 2: 保存单条数据")
    print("=" * 60)
    try:
        result = save_research_data(
            topic_code="AI",
            title="GPT-5发布测试",
            content="这是测试内容：OpenAI宣布GPT-5模型即将发布",
            source_url="https://test.example.com",
            tags='["技术", "大模型"]'
        )
        print(result)
        return True
    except Exception as e:
        print(f"❌ 保存数据失败: {e}")
        return False

def test_batch_save():
    """测试批量保存"""
    print("\n" + "=" * 60)
    print("测试 3: 批量保存数据")
    print("=" * 60)
    try:
        data_list = [
            {
                "title": "AI监管政策",
                "content": "欧盟通过AI法案，规范AI应用",
                "tags": ["政策"]
            },
            {
                "title": "AI芯片突破",
                "content": "英伟达发布H200芯片，性能提升30%",
                "tags": ["硬件"]
            }
        ]
        result = batch_save_research_data(
            topic_code="AI",
            data_list=json.dumps(data_list, ensure_ascii=False)
        )
        print(result)
        return True
    except Exception as e:
        print(f"❌ 批量保存失败: {e}")
        return False

def test_organize():
    """测试整理数据"""
    print("\n" + "=" * 60)
    print("测试 4: 整理数据")
    print("=" * 60)
    try:
        result = organize_research_data(
            id_list="1,2,3",
            summary="AI行业2024年Q4重要进展汇总",
            category="行业动态",
            key_points='["GPT-5发布", "欧盟AI法案", "英伟达H200"]'
        )
        print(result)
        return True
    except Exception as e:
        print(f"❌ 整理数据失败: {e}")
        return False

def test_analyze():
    """测试分析数据"""
    print("\n" + "=" * 60)
    print("测试 5: 分析数据")
    print("=" * 60)
    try:
        result = analyze_research_data(
            id_list="1,2,3",
            analysis_type="趋势分析",
            conclusion="AI行业呈现大模型竞争加剧、监管趋严、硬件加速三大趋势",
            evidence="基于3条关键数据点",
            confidence=0.9
        )
        print(result)
        return True
    except Exception as e:
        print(f"❌ 分析数据失败: {e}")
        return False

def test_generate_document():
    """测试生成文档"""
    print("\n" + "=" * 60)
    print("测试 6: 生成文档")
    print("=" * 60)
    try:
        result = generate_document(
            id_list="1,2,3",
            document_content="# AI行业研究报告\n\n## 1. 技术进展\nGPT-5即将发布，性能大幅提升。\n\n## 2. 政策监管\n欧盟通过AI法案，规范行业发展。\n\n## 3. 硬件支持\n英伟达发布H200芯片，算力大幅提升。",
            version=1
        )
        print(result)
        return True
    except Exception as e:
        print(f"❌ 生成文档失败: {e}")
        return False

def test_query():
    """测试查询数据"""
    print("\n" + "=" * 60)
    print("测试 7: 查询数据")
    print("=" * 60)
    try:
        result = query_research_data(
            topic_code="AI",
            is_organized=True,
            limit=5
        )
        print(result[:500] + "..." if len(result) > 500 else result)
        return True
    except Exception as e:
        print(f"❌ 查询数据失败: {e}")
        return False

def test_stats():
    """测试统计信息"""
    print("\n" + "=" * 60)
    print("测试 8: 统计信息")
    print("=" * 60)
    try:
        result = get_research_stats(topic_code="AI")
        print(result)
        return True
    except Exception as e:
        print(f"❌ 获取统计失败: {e}")
        return False

def test_full_content():
    """测试获取完整内容"""
    print("\n" + "=" * 60)
    print("测试 9: 获取完整内容")
    print("=" * 60)
    try:
        result = get_full_content(data_id=1)
        print(result[:800] + "..." if len(result) > 800 else result)
        return True
    except Exception as e:
        print(f"❌ 获取完整内容失败: {e}")
        return False

def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("🧪 主题研报SQL工具测试套件")
    print("=" * 60)
    print(f"数据库地址: {os.getenv('DATABASE_URL', '未设置')}")
    print("=" * 60)

    tests = [
        ("数据库初始化", test_init),
        ("保存单条数据", test_save_data),
        ("批量保存数据", test_batch_save),
        ("整理数据", test_organize),
        ("分析数据", test_analyze),
        ("生成文档", test_generate_document),
        ("查询数据", test_query),
        ("统计信息", test_stats),
        ("获取完整内容", test_full_content),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ {name} 测试异常: {e}")
            failed += 1

    print("\n" + "=" * 60)
    print(f"测试完成: ✅ {passed} 个通过，❌ {failed} 个失败")
    print("=" * 60)

    if failed == 0:
        print("\n🎉 所有测试通过！工具可以正常使用。")
        return 0
    else:
        print(f"\n⚠️  有 {failed} 个测试失败，请检查配置。")
        return 1

if __name__ == "__main__":
    exit(main())
