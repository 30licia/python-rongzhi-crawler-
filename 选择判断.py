from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import time
import os
import sys

print("=" * 70)
print("融智云考自动爬取工具 V13.0 嘉炜牛逼")
print("自动选择第7行作为题目 | 爬取上限300题 | 仅生成Word文档")
print("功能：判断题自动识别 | 无选项题目自动跳过 ")
print("=" * 70)

# 配置项 - 修改为你的Edge驱动实际路径
EDGE_DRIVER_PATH = r"C:\Users\dell\Desktop\msedgedriver.exe"
DEBUG_ADDRESS = "127.0.0.1:9222"

def connect_browser():
    """连接浏览器"""
    try:
        # 验证驱动文件是否存在
        if not os.path.exists(EDGE_DRIVER_PATH):
            print(f"❌ Edge驱动文件不存在: {EDGE_DRIVER_PATH}")
            print("请下载对应版本的msedgedriver.exe放到桌面")
            return None
        
        edge_options = Options()
        edge_options.add_experimental_option("debuggerAddress", DEBUG_ADDRESS)
        
        # 显式指定驱动路径
        service = Service(executable_path=EDGE_DRIVER_PATH)
        driver = webdriver.Edge(service=service, options=edge_options)
        
        print("✅ 浏览器连接成功  ")
        
        for handle in driver.window_handles:
            driver.switch_to.window(handle)
            if "融智云考" in driver.title:
                print(f"✅ 已切换到: {driver.title}")
                return driver
        
        driver.switch_to.window(driver.window_handles[0])
        return driver
        
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        print("\n📌 解决方法：")
        print("1. 确认msedgedriver.exe文件在指定路径：", EDGE_DRIVER_PATH)
        print("2. 确认Edge浏览器已开启调试模式：")
        print("   - 关闭所有Edge窗口")
        print("   - 按Win+R，输入：msedge --remote-debugging-port=9222")
        print("3. 确认驱动版本与Edge浏览器版本匹配")
        return None

def init_document():
    """初始化Word文档"""
    doc = Document()
    title = doc.add_heading('融智云考题库', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    from datetime import datetime
    time_str = datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")
    subtitle = doc.add_paragraph(f"生成时间：{time_str}")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    
    style = doc.styles['Normal']
    style.font.name = '宋体'
    style.font.size = Pt(10.5)
    
    return doc

def extract_question_line_7(driver):
    """自动提取第7行作为题目"""
    print("\n🔍 提取题目内容（自动选择第7行）...  ")
    
    try:
        # 获取页面所有文本
        all_text = driver.find_element(By.TAG_NAME, "body").text
        lines = [line.strip() for line in all_text.split('\n') if line.strip()]
        
        print(f"📊 页面共 {len(lines)} 行文本")
        
        # 显示前15行内容（用于调试）
        print("📝 页面内容预览:")
        for i, line in enumerate(lines[:15]):
            print(f"  {i+1:2d}. {line[:100]}...")
        
        # 自动选择第7行（索引6）
        if len(lines) >= 7:
            question = lines[6]
            print(f"🎯 自动选择第7行作为题目: {question[:100]}...  ")
            
            # 检查是否是有效题目
            if ('（' in question and '）' in question) or len(question) > 20:
                return question
            else:
                print(f"⚠️ 第7行可能不是题目: {question[:50]}...")
                return find_alternative_question(lines)
        else:
            print(f"⚠️ 页面行数不足7行，只有{len(lines)}行")
            return find_alternative_question(lines)
    
    except Exception as e:
        print(f"❌ 提取题目失败: {e}")
        return None  # 返回None表示提取失败

def find_alternative_question(lines):
    """备用方法：如果第7行不是题目，寻找其他可能的题目"""
    print("🔍 备用方法：智能查找题目...")
    
    # 排除关键词
    exclude_keywords = ['练习', '自测', '首页', '李嘉炜', '2025-2026', 'copy']
    
    # 查找包含括号的行（典型题目格式）
    for i, line in enumerate(lines):
        if ('（' in line and '）' in line and 
            len(line) > 20 and
            not any(keyword in line for keyword in exclude_keywords)):
            print(f"🎯 找到带括号的题目（第{i+1}行）: {line[:80]}...")
            return line
    
    # 查找最长的非选项行
    candidate_lines = []
    for i, line in enumerate(lines):
        if (len(line) > 30 and 
            not line.startswith(('A', 'B', 'C', 'D', '对', '错')) and
            not any(keyword in line for keyword in exclude_keywords)):
            candidate_lines.append((i, line))
    
    if candidate_lines:
        candidate_lines.sort(key=lambda x: len(x[1]), reverse=True)
        selected_idx, selected_line = candidate_lines[0]
        print(f"🎯 选择最长行作为题目（第{selected_idx+1}行）: {selected_line[:80]}..  盗版必究")
        return selected_line
    
    return None  # 未找到有效题目

def extract_options_auto(driver):
    """自动提取选项，识别判断题（对/错）"""
    print("\n🔍 提取选项...")
    options = {"A": "", "B": "", "C": "", "D": ""}
    is_judgment = False  # 是否是判断题
    
    try:
        all_text = driver.find_element(By.TAG_NAME, "body").text
        lines = [line.strip() for line in all_text.split('\n') if line.strip()]
        
        # 优先检查是否是判断题（包含对/错选项）
        judgment_keywords = ['对', '错', '正确', '错误', '是', '否']
        judgment_count = sum(1 for line in lines if any(key in line for key in judgment_keywords))
        
        if judgment_count >= 2 and len([l for l in lines if l.startswith(('A', 'B', 'C', 'D'))]) == 0:
            is_judgment = True
            print("🎯 识别为判断题（包含对/错选项）")
            return options, is_judgment
        
        # 查找选择题选项（A/B/C/D）
        option_positions = {}
        for i, line in enumerate(lines):
            if line in ["A", "B", "C", "D"]:
                letter = line
                option_positions[letter] = i
        
        print(f"🎯 找到选项字母位置: {option_positions}")
        
        # 提取选项内容
        has_options = False
        for letter, pos in option_positions.items():
            if pos + 1 < len(lines):
                content = lines[pos + 1]
                if content not in ["A", "B", "C", "D"] and len(content) > 1:
                    options[letter] = content
                    has_options = True
                    print(f"  ✅ 选项{letter}: {content[:40]}")
        
        # 显示提取结果
        print("\n📋 提取到的选项:")
        if has_options:
            for key in "ABCD":
                if options[key]:
                    print(f"  {key}. {options[key][:50]}")
        else:
            print("  ⚠️ 未提取到任何选项")
            # 二次检查是否是隐藏的判断题
            if any('判断' in line or '是否' in line for line in lines[:20]):
                is_judgment = True
                print("🎯 识别为判断题（题目包含判断关键词）")
        
        return options, is_judgment
    
    except Exception as e:
        print(f"❌ 提取选项失败: {e}")
        return options, is_judgment

def extract_correct_answer_simple(driver, is_judgment):
    """简化版答案提取，适配判断题"""
    print("\n🔍 查找正确答案...")
    
    try:
        if is_judgment:
            # 判断题答案提取（对/错）
            selected_elements = driver.find_elements(By.XPATH,
                "//input[@checked] | //div[contains(@class, 'selected')] | "
                "//li[contains(@class, 'selected')] | //span[contains(@class, 'active')]"
            )
            
            for elem in selected_elements:
                text = elem.text.strip()
                if text in ['对', '错', '正确', '错误', '是', '否']:
                    print(f"✅ 找到判断题答案: {text}  嘉炜牛逼")
                    return text
            
            # 从页面文本中查找答案关键词
            all_text = driver.find_element(By.TAG_NAME, "body").text
            if '正确答案：' in all_text:
                answer = all_text.split('正确答案：')[1].split('\n')[0].strip()
                if answer in ['对', '错', '正确', '错误']:
                    print(f"✅ 从文本中提取判断题答案: {answer}  嘉炜牛逼")
                    return answer
            return ""
        
        # 选择题答案提取（A/B/C/D）
        selected_elements = driver.find_elements(By.XPATH,
            "//input[@checked] | "
            "//div[contains(@class, 'selected')] | "
            "//li[contains(@class, 'selected')]"
        )
        
        if selected_elements:
            answer_letters = []
            for elem in selected_elements:
                text = elem.text.strip()
                value = elem.get_attribute("value") or ""
                
                for check_text in [text, value]:
                    if check_text:
                        if check_text in ["A", "B", "C", "D"]:
                            answer_letters.append(check_text)
                        elif len(check_text) > 0 and check_text[0] in "ABCD":
                            answer_letters.append(check_text[0])
            
            if answer_letters:
                answer_letters = sorted(set(answer_letters))
                answer = "".join(answer_letters)
                print(f"✅ 找到正确答案: {answer}  ")
                return answer
    
    except Exception as e:
        print(f"❌ 查找答案失败: {e}")
    
    return ""

def click_next_button(driver):
    """点击下一题按钮"""
    try:
        wait = WebDriverWait(driver, 5)
        next_btn = wait.until(
            EC.element_to_be_clickable((By.XPATH, '//div[@class="swiper-button-next"]'))
        )
        
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", next_btn)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", next_btn)
        print("✅ 已点击下一题按钮")
        time.sleep(2.5)
        return True
        
    except Exception as e:
        print(f"❌ 点击下一题失败: {e}")
        
        try:
            buttons = driver.find_elements(By.XPATH, 
                "//button[contains(text(), '下一题') or contains(text(), '确定') or contains(text(), '下一步')] | "
                "//div[contains(text(), '下一题') or contains(@class, 'next')] | "
                "//span[contains(text(), '下一题')]"
            )
            for btn in buttons:
                if btn.is_displayed() and btn.is_enabled():
                    driver.execute_script("arguments[0].click();", btn)
                    print("✅ 已点击备用按钮")
                    time.sleep(2)
                    return True
        except:
            pass
        
        return False

def add_to_word(doc, q_num, q_type, question, options, answer=""):
    """添加题目到Word"""
    p = doc.add_paragraph()
    run = p.add_run(f"第{q_num}题 【{q_type}】")
    run.bold = True
    run.font.size = Pt(12)
    
    if question:
        p = doc.add_paragraph(question)
        p.paragraph_format.first_line_indent = Pt(21)
    
    # 判断题显示
    if q_type == "判断题":
        p = doc.add_paragraph("选项：对 / 错")
        p.paragraph_format.left_indent = Pt(21)
    # 选择题显示
    elif any(options.values()):
        doc.add_paragraph("选项：")
        for key in "ABCD":
            if options[key]:
                p = doc.add_paragraph(f"{key}. {options[key]}")
                p.paragraph_format.left_indent = Pt(21)
    
    if answer:
        p = doc.add_paragraph()
        run = p.add_run(f"正确答案：{answer}")
        run.bold = True
        run.font.color.rgb = RGBColor(255, 0, 0)
    
    doc.add_paragraph("─" * 50)
    doc.add_paragraph()

def save_document(doc, q_num):
    """保存Word文档到桌面"""
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    word_file = f"融智云考题库_{timestamp}.docx"
    
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
    full_path = os.path.join(desktop_path, word_file)
    doc.save(full_path)
    
    return full_path

def main():
    """主程序"""
    doc = init_document()
    driver = connect_browser()
    
    if not driver:
        input("\n按回车退出...")
        return
    
    try:
        print("\n🎯 开始自动爬取题目...")
        print("📌 设置：自动选择第7行作为题目 | 爬取上限300题 | 无选项自动跳过")
        print("=" * 60)
        
        question_num = 1          # 题目序号（仅计数有效题目）
        total_scanned = 0         # 扫描过的题目总数
        skipped_questions = 0     # 跳过的题目数
        total_questions = 0       # 有效题目数
        
        while True:
            total_scanned += 1
            print(f"\n📝 扫描第 {total_scanned} 题（有效序号：{question_num}）")
            print("-" * 50)
            
            # 提取题目（返回None表示提取失败）
            question = extract_question_line_7(driver)
            if not question:
                print("❌ 未提取到有效题目，跳过")
                skipped_questions += 1
            else:
                # 提取选项和判断是否是判断题
                options, is_judgment = extract_options_auto(driver)
                
                # 判断是否需要跳过（无选项且不是判断题）
                has_valid_options = any(options.values()) or is_judgment
                if not has_valid_options:
                    print("❌ 未发现有效选项且不是判断题，跳过本题")
                    skipped_questions += 1
                else:
                    # 确定题型
                    q_type = "判断题" if is_judgment else "选择题"
                    
                    # 提取答案
                    answer = extract_correct_answer_simple(driver, is_judgment)
                    
                    # 显示结果
                    print(f"\n📌 提取结果:")
                    print(f"题型: {q_type}")
                    print(f"题目: {question[:100]}...")
                    
                    if q_type == "判断题":
                        print("选项: 对 / 错")
                    else:
                        print("选项:")
                        for key in "ABCD":
                            if options[key]:
                                print(f"  {key}. {options[key][:50]}")
                    
                    if answer:
                        print(f"✅ 正确答案: {answer}")
                    
                    # 添加到Word
                    add_to_word(doc, question_num, q_type, question, options, answer)
                    total_questions += 1
                    question_num += 1
            
            # 点击下一题
            print("\n🔄 切换到下一题...")
            if not click_next_button(driver):
                print("❌ 自动切换失败")
                choice = input("请手动点击向右箭头，完成后输入1继续，输入q退出: ")
                if choice.lower() == 'q':
                    break
                elif choice == '1':
                    time.sleep(1)
            
            # 每5题保存一次
            if total_questions > 0 and total_questions % 5 == 0:
                word_file = save_document(doc, total_questions)
                print(f"\n💾 已保存Word文档到桌面: {os.path.basename(word_file)}")
            
            # 终止条件
            if total_scanned >= 300:
                print("⚠️ 已达到最大扫描数限制（300题）")
                break
        
        # 最终保存
        if total_questions > 0:
            word_file = save_document(doc, total_questions)
        else:
            word_file = "无有效题目，未生成文档"
        
        # 输出统计信息
        print(f"\n{'='*70}")
        print(f"🎉 爬取完成！")
        print(f"📊 统计信息:")
        print(f"   总扫描题目数: {total_scanned}")
        print(f"   有效题目数: {total_questions}")
        print(f"   跳过题目数: {skipped_questions}")
        print(f"💾 保存结果:")
        if total_questions > 0:
            print(f"   📄 Word文档已保存到桌面: {os.path.basename(word_file)}")
        else:
            print(f"   ❌ 无有效题目，未生成文档")
        print(f"{'='*70}")
    
    except KeyboardInterrupt:
        print("\n⚠️ 用户中断")
        if total_questions > 0:
            word_file = save_document(doc, total_questions)
            print(f"💾 已保存 {total_questions} 道题目到桌面: {os.path.basename(word_file)}")
    
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if 'driver' in locals() and driver:
            print("\n关闭浏览器...")
            driver.quit()
        input("按回车退出...  ")

if __name__ == "__main__":
    main()