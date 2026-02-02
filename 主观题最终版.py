from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import time
import os
import sys
import urllib3

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

print("=" * 70)
print("融智云考主观题截图工具 V2.2（含答案+还原浏览器连接） 嘉炜牛逼")
print("功能：截图+答案提取 | 精准匹配XPath | 自动嵌入Word | 爬取上限300题")
print("=" * 70)

# 配置项（还原最初的路径配置）
EDGE_DRIVER_PATH = r"C:\Users\dell\Desktop\msedgedriver.exe"
DEBUG_ADDRESS = "127.0.0.1:9222"
SCREENSHOT_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "融智云考题目截图")

# ========== 核心XPath配置 ==========
# 题目区域XPath
QUESTION_AREA_XPATHS = [
    '//*[@id="student_practice_swiper"]/div[1]/div/div[1]',
    '//*[@id="student_practice_swiper"]/div[2]/div/div[1]',
]
# 兜底题目XPath
BACKUP_AREA_XPATHS = [
    '//*[@id="student_practice_swiper"]/div[3]/div/div[1]',
    '//*[@id="student_practice_swiper"]//div[contains(@class, "swiper-slide")]/div/div[1]',
    '//*[@id="student_practice_swiper"]'
]
# 答案相关XPath（你提供的）
SHOW_ANSWER_BTN_XPATHS = [
    '//*[@id="student_practice_swiper"]/div[1]/div/div[2]/a',  # 显示答案按钮
    '//*[@id="student_practice_swiper"]/div[2]/div/div[2]/a',
    '//*[@id="student_practice_swiper"]//div/div/div[2]/a[contains(text(), "显示答案")]'
]
ANSWER_CONTENT_XPATHS = [
    '//*[@id="student_practice_swiper"]/div[1]/div/div[3]/div[1]',  # 答案内容
    '//*[@id="student_practice_swiper"]/div[2]/div/div[3]/div[1]',
    '//*[@id="student_practice_swiper"]//div/div/div[3]/div[1]'
]

def init_screenshot_dir():
    """初始化截图目录（原版本逻辑）"""
    if not os.path.exists(SCREENSHOT_DIR):
        os.makedirs(SCREENSHOT_DIR)
        print(f"✅ 已创建截图目录: {SCREENSHOT_DIR}")
    else:
        print(f"✅ 截图目录已存在: {SCREENSHOT_DIR}")

# ========== 还原最初的连接浏览器函数 ==========
def connect_browser():
    """连接浏览器（调试模式）- 完全还原最初版本"""
    try:
        if not os.path.exists(EDGE_DRIVER_PATH):
            print(f"❌ Edge驱动文件不存在: {EDGE_DRIVER_PATH}")
            print("请下载对应版本的msedgedriver.exe放到桌面")
            return None
        
        edge_options = Options()
        edge_options.add_experimental_option("debuggerAddress", DEBUG_ADDRESS)
        # 禁用缩放+强制高清显示（保留原优化，不影响使用）
        edge_options.add_argument("--force-device-scale-factor=1")
        edge_options.add_argument("--high-dpi-support=1")
        edge_options.add_argument("--disable-gpu")
        
        service = Service(executable_path=EDGE_DRIVER_PATH)
        driver = webdriver.Edge(service=service, options=edge_options)
        
        # 窗口最大化（原版本逻辑）
        driver.maximize_window()
        time.sleep(1)  # 等待窗口最大化完成
        
        print("✅ 浏览器连接成功  嘉炜牛逼")
        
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
    """初始化Word文档（新增答案标题）"""
    doc = Document()
    title = doc.add_heading('融智云考主观题题库（含答案版）', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    from datetime import datetime
    time_str = datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")
    subtitle = doc.add_paragraph(f"生成时间：{time_str} | 共包含题目截图+答案")
    for run in subtitle.runs:
        run.font.name = '宋体'
        run.font.size = Pt(10.5)
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    
    style = doc.styles['Normal']
    style.font.name = '宋体'
    style.font.size = Pt(10.5)
    
    return doc

def click_show_answer(driver):
    """点击显示答案按钮（新增功能）"""
    try:
        for xpath in SHOW_ANSWER_BTN_XPATHS:
            try:
                answer_btn = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, xpath))
                )
                if answer_btn:
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", answer_btn)
                    time.sleep(0.5)
                    driver.execute_script("arguments[0].click();", answer_btn)
                    time.sleep(1)
                    print(f"✅ 点击显示答案按钮成功（XPath：{xpath}）")
                    return True
            except:
                continue
        print("❌ 未找到显示答案按钮，跳过答案提取")
        return False
    except Exception as e:
        print(f"❌ 点击显示答案按钮失败：{str(e)[:100]}")
        return False

def extract_answer_content(driver):
    """提取答案内容（新增功能）"""
    try:
        for xpath in ANSWER_CONTENT_XPATHS:
            try:
                answer_element = WebDriverWait(driver, 5).until(
                    EC.visibility_of_element_located((By.XPATH, xpath))
                )
                if answer_element:
                    answer_text = answer_element.text.strip()
                    if answer_text:
                        print(f"✅ 提取答案成功：{answer_text[:50]}..." if len(answer_text) > 50 else f"✅ 提取答案成功：{answer_text}")
                        return answer_text
            except:
                continue
        print("❌ 未提取到答案内容")
        return ""
    except Exception as e:
        print(f"❌ 提取答案失败：{str(e)[:100]}")
        return ""

def capture_question_screenshot(driver, q_num):
    """截取题目区域截图（原版本逻辑）"""
    print(f"\n📸 截取第{q_num}题区域截图...")
    screenshot_path = ""
    
    try:
        target_element = None
        # 先试核心XPath
        for idx, xpath in enumerate(QUESTION_AREA_XPATHS):
            try:
                target_element = WebDriverWait(driver, 8).until(
                    EC.visibility_of_element_located((By.XPATH, xpath))
                )
                if target_element:
                    print(f"✅ 命中题目XPath [{xpath}]")
                    break
            except:
                continue
        
        # 核心XPath没命中，试兜底XPath
        if not target_element:
            for idx, xpath in enumerate(BACKUP_AREA_XPATHS):
                try:
                    target_element = WebDriverWait(driver, 5).until(
                        EC.visibility_of_element_located((By.XPATH, xpath))
                    )
                    if target_element:
                        print(f"✅ 使用兜底XPath [{xpath}]")
                        break
                except:
                    continue
        
        if target_element:
            driver.execute_script("""
                arguments[0].scrollIntoView({
                    block: 'center',
                    inline: 'center'
                });
            """, target_element)
            time.sleep(1)
            
            screenshot_name = f"第{q_num}题_精准截图_{int(time.time())}.png"
            screenshot_path = os.path.join(SCREENSHOT_DIR, screenshot_name)
            
            with open(screenshot_path, 'wb') as f:
                f.write(target_element.screenshot_as_png)
            
            print(f"✅ 第{q_num}题截图成功: {screenshot_name}")
        
        else:
            print("❌ 定位题目失败，截取整个swiper区域")
            swiper_element = driver.find_element(By.XPATH, '//*[@id="student_practice_swiper"]')
            screenshot_name = f"第{q_num}题_swiper区域截图_{int(time.time())}.png"
            screenshot_path = os.path.join(SCREENSHOT_DIR, screenshot_name)
            
            with open(screenshot_path, 'wb') as f:
                f.write(swiper_element.screenshot_as_png)
            
            print(f"✅ 第{q_num}题swiper区域截图成功: {screenshot_name}")
        
        return screenshot_path
    
    except Exception as e:
        print(f"❌ 截取第{q_num}题截图失败: {str(e)[:100]}")
        try:
            screenshot_name = f"第{q_num}题_全屏兜底截图_{int(time.time())}.png"
            screenshot_path = os.path.join(SCREENSHOT_DIR, screenshot_name)
            driver.save_screenshot(screenshot_path)
            print(f"⚠️ 第{q_num}题使用全屏兜底截图: {screenshot_name}")
            return screenshot_path
        except:
            return ""

def is_subjective_question(driver):
    """判断是否为主观题（原版本逻辑）"""
    try:
        page_text = driver.find_element(By.TAG_NAME, "body").text.lower()
        objective_signs = [
            'a、', 'b、', 'c、', 'd、', 'a.', 'b.', 'c.', 'd.',
            '对', '错', '正确答案：', '标准答案：'
        ]
        obj_count = sum([1 for sign in objective_signs if sign in page_text])
        
        subj_signs = ['计算', '试求', '分析', '说明', '论述', '解答', '推导', '证明', '求解']
        subj_count = sum([1 for sign in subj_signs if sign in page_text])
        
        return obj_count < 2 or subj_count > 0
    except:
        return True

def click_next_button(driver):
    """点击下一题按钮（原版本逻辑）"""
    try:
        next_btn_xpaths = [
            '//div[@class="swiper-button-next"]',
            '//button[contains(text(), "下一题")]',
            '//div[contains(text(), "下一题")]',
            '//*[@id="student_practice_swiper"]//div[contains(@class, "next")]'
        ]
        
        for xpath in next_btn_xpaths:
            try:
                next_btn = WebDriverWait(driver, 8).until(
                    EC.element_to_be_clickable((By.XPATH, xpath))
                )
                if next_btn:
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", next_btn)
                    time.sleep(0.5)
                    driver.execute_script("arguments[0].click();", next_btn)
                    print("✅ 已点击下一题按钮")
                    time.sleep(2)
                    return True
            except:
                continue
        
        print("❌ 未找到下一题按钮")
        return False
        
    except Exception as e:
        print(f"❌ 点击下一题失败: {str(e)[:100]}")
        return False

def add_question_to_word(doc, q_num, screenshot_path, answer_text):
    """将题目截图+答案添加到Word（新增答案插入）"""
    # 题目编号（原格式）
    p = doc.add_paragraph()
    run = p.add_run(f"第{q_num}题")
    run.bold = True
    run.font.size = Pt(14)
    run.font.name = '宋体'
    run.font.color.rgb = RGBColor(0, 51, 102)
    
    # 插入题目截图（原逻辑）
    if screenshot_path and os.path.exists(screenshot_path):
        try:
            img_paragraph = doc.add_paragraph()
            img_run = img_paragraph.add_run()
            img_run.add_picture(screenshot_path, width=Inches(6))
            img_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            print(f"✅ 第{q_num}题截图已插入Word")
        except Exception as e:
            print(f"❌ 插入第{q_num}题截图失败: {str(e)[:100]}")
            p = doc.add_paragraph(f"⚠️ 第{q_num}题截图插入失败")
            for run in p.runs:
                run.font.color.rgb = RGBColor(255, 0, 0)
                run.font.name = '宋体'
    else:
        p = doc.add_paragraph(f"⚠️ 第{q_num}题无有效截图")
        for run in p.runs:
            run.font.color.rgb = RGBColor(255, 0, 0)
            run.font.name = '宋体'
    
    # 新增：插入答案
    doc.add_paragraph()
    answer_title = doc.add_paragraph()
    answer_title_run = answer_title.add_run("参考答案：")
    answer_title_run.bold = True
    answer_title_run.font.size = Pt(12)
    answer_title_run.font.name = '宋体'
    answer_title_run.font.color.rgb = RGBColor(204, 0, 0)
    
    if answer_text:
        answer_para = doc.add_paragraph(answer_text)
        for run in answer_para.runs:
            run.font.name = '宋体'
            run.font.size = Pt(11)
            run.font.color.rgb = RGBColor(0, 0, 0)
        print(f"✅ 第{q_num}题答案已插入Word")
    else:
        answer_para = doc.add_paragraph("⚠️ 未提取到答案内容")
        for run in answer_para.runs:
            run.font.color.rgb = RGBColor(255, 0, 0)
            run.font.name = '宋体'
    
    # 分隔线（原格式）
    p = doc.add_paragraph("=" * 80)
    for run in p.runs:
        run.font.name = '宋体'
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(150, 150, 150)
    doc.add_paragraph("\n\n")

def save_document(doc, total_questions):
    """保存Word文档（原逻辑+答案标识）"""
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    word_file = f"融智云考主观题题库_含答案_{total_questions}题_{timestamp}.docx"
    
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
    full_path = os.path.join(desktop_path, word_file)
    
    # 更新副标题
    for para in doc.paragraphs:
        if "生成时间：" in para.text and "共包含题目截图+答案" in para.text:
            for run in para.runs:
                run.text = f"生成时间：{timestamp.replace('_', ' ')} | 共包含{total_questions}道题目（含答案）"
            break
    
    doc.save(full_path)
    print(f"\n💾 Word文档已保存到桌面: {word_file}")
    return full_path

def main():
    """主程序（原逻辑+答案提取）"""
    init_screenshot_dir()
    doc = init_document()
    driver = connect_browser()
    
    if not driver:
        input("\n按回车退出...")
        return
    
    try:
        print("\n🎯 开始批量处理主观题（截图+答案提取）...")
        print("📌 定位层级：student_practice_swiper | 爬取上限：300题")
        print("=" * 60)
        
        question_num = 1
        total_scanned = 0
        total_screenshots = 0
        total_answers = 0
        skipped_questions = 0
        
        while True:
            total_scanned += 1
            print(f"\n{'='*60}")
            print(f"处理第 {total_scanned} 题（有效题号：{question_num}）")
            print(f"{'='*60}")
            
            # 判断是否为主观题
            if not is_subjective_question(driver):
                print("❌ 检测到客观题，跳过")
                skipped_questions += 1
            else:
                # 新增：点击显示答案 + 提取答案
                answer_clicked = click_show_answer(driver)
                answer_text = extract_answer_content(driver) if answer_clicked else ""
                if answer_text:
                    total_answers += 1
                
                # 原逻辑：截图
                screenshot_path = capture_question_screenshot(driver, question_num)
                
                # 原逻辑：添加到Word（新增答案参数）
                if screenshot_path and os.path.exists(screenshot_path):
                    add_question_to_word(doc, question_num, screenshot_path, answer_text)
                    total_screenshots += 1
                    question_num += 1
                else:
                    print("❌ 截图失败，跳过本题")
                    skipped_questions += 1
            
            # 原逻辑：切换下一题
            print("\n🔄 切换到下一题...")
            if not click_next_button(driver):
                print("❌ 自动切换失败，请手动点击下一题")
                choice = input("手动切换完成后输入1继续，输入q退出: ")
                if choice.lower() == 'q':
                    break
                elif choice == '1':
                    time.sleep(1.5)
            
            # 原逻辑：每5题保存
            if total_screenshots > 0 and total_screenshots % 5 == 0:
                save_document(doc, total_screenshots)
            
            # 原逻辑：上限300题
            if total_scanned >= 300:
                print("\n⚠️ 已达到最大扫描数（300题），停止爬取")
                break
        
        # 原逻辑：最终保存
        if total_screenshots > 0:
            final_file = save_document(doc, total_screenshots)
        else:
            final_file = "无有效截图，未生成文档"
        
        # 新增：答案统计
        print(f"\n{'='*70}")
        print(f"🎉 任务完成！")
        print(f"📊 最终统计：")
        print(f"   总扫描题目数：{total_scanned}")
        print(f"   有效主观题截图数：{total_screenshots}")
        print(f"   成功提取答案数：{total_answers}")
        print(f"   跳过题目数：{skipped_questions}")
        print(f"💾 保存结果：")
        if total_screenshots > 0:
            print(f"   📄 Word文档：{final_file}")
            print(f"   🖼️ 截图文件夹：{SCREENSHOT_DIR}")
        else:
            print(f"   ❌ 无有效截图，未生成文档")
        print(f"{'='*70}")
    
    except KeyboardInterrupt:
        print("\n⚠️ 用户手动中断程序")
        if total_screenshots > 0:
            save_document(doc, total_screenshots)
            print(f"💾 已保存 {total_screenshots} 道题的截图+答案到Word")
    
    except Exception as e:
        print(f"\n❌ 程序异常：{str(e)[:200]}")
        import traceback
        traceback.print_exc()
        if total_screenshots > 0:
            save_document(doc, total_screenshots)
    
    finally:
        if 'driver' in locals() and driver:
            print("\n关闭浏览器...")
            driver.quit()
        input("\n按回车退出程序...")

if __name__ == "__main__":
    main()