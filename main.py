<<<<<<< HEAD
import os
import sys
import io
from dotenv import load_dotenv

from openai import OpenAI

# ==============================================================================
# 🛠️ 核心修复：强制重置标准输入输出编码为 UTF-8
# ==============================================================================
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stdin.reconfigure(encoding='utf-8')
except AttributeError:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')
# ==============================================================================

# 配置 API Key
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("❌ 错误：未找到 API Key。")
    print("请确保目录下有一个 .env 文件，并且包含 OPENAI_API_KEY=sk-...")
    input("按回车键退出...")
    sys.exit()
client = OpenAI(api_key=api_key)


def select_language():
    """
    让用户选择输出提示词的语言
    """
    print("\n🌐 请选择生成的提示词语言 (Select Output Language):")
    print("1. English (推荐 - 适合 Sora, Runway, Midjourney)")
    print("2. 中文 (Chinese - 限制 500 字以内)")

    choice = input("请输入数字 [默认 1]: ").strip()

    if choice == "2":
        return "Chinese"
    else:
        return "English"


def generate_video_prompt(scene, subject, elements, camera_move, target_language="English"):
    """
    接收输入，根据 target_language 输出对应语言的高质量视频提示词
    """

    # --- 针对中文的特殊限制逻辑 ---
    limit_instruction = ""
    if target_language == "Chinese":
        # 如果是中文，强制添加字数限制指令
        limit_instruction = "CRITICAL CONSTRAINT: Strictly limit the output to **under 500 Chinese characters**. Within the limit, maximize the density of descriptive details."

    # 动态构建 System Prompt
    system_instruction = f"""
    You are an expert AI Video Prompt Engineer.

    Task:
    1. Analyze the user's input.
    2. Expand the concepts into a HIGH-FIDELITY video generation prompt.
    3. Ensure the output is in **{target_language}**.
    4. {limit_instruction}

    Expansion Guidelines:
    - **Visuals**: Add photorealistic textures, materials.
    - **Atmosphere**: Create a strong mood (ASMR, dreamcore, cinematic).
    - **Lighting**: Specify volumetric lighting, color palette.
    - **Camera**: Use professional camera terminology.

    **Output Format:** Output ONLY a single, refined paragraph in **{target_language}**. Do not include any other text.
    """

    user_content = f"""
    **User Input Requirements:**
    - Scene/Vibe: {scene}
    - Main Subject: {subject}
    - Elements: {elements}
    - Camera Movement: {camera_move}

    Generate the prompt in {target_language} now.
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_content}
            ],
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"API Error: {e}"


def main():
    print("\n--- 🎬 AI 视频提示词生成器 (多语言版+字数控制) ---")

    # 1. 第一步先选择语言
    target_lang = select_language()
    print(f"✅ 已选择输出语言: {target_lang}")
    if target_lang == "Chinese":
        print("   (已激活中文模式：细节最大化，字数限制 < 500)\n")
    else:
        print("   (已激活英文模式：不限字数，适合 Runway/Sora)\n")

    # 输入处理
    def get_input(prompt_text, default_value):
        try:
            user_input = input(f"{prompt_text} [默认: {default_value}]: ").strip()
            return user_input if user_input else default_value
        except UnicodeDecodeError:
            return default_value

    scene = get_input("1. 场景 (Scene)", "温暖木制海底舱室")
    subject = get_input("2. 主体 (Subject)", "床铺")
    elements = get_input("3. 元素 (Elements)", "观察玻璃窗，海龟，鲸鱼")
    camera_move = get_input("4. 运镜 (Camera)", "轻微向内移动")

    print("\n" + "-" * 40)
    print(f"正在处理: {scene} | 目标语言: {target_lang}...")
    print("AI 正在进行：语义理解 -> 细节扩充 -> 语言转译...")
    print("-" * 40 + "\n")

    # 2. 将选择的语言传给生成函数
    final_prompt = generate_video_prompt(scene, subject, elements, camera_move, target_lang)

    print(f"✅ **生成的视频提示词 ({target_lang}):**")
    print("=" * 40)
    print(final_prompt)
    print("=" * 40)
    print("\n完成。")


if __name__ == "__main__":
=======
import os
import sys
import io
from dotenv import load_dotenv

from openai import OpenAI

# ==============================================================================
# 🛠️ 核心修复：强制重置标准输入输出编码为 UTF-8
# ==============================================================================
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stdin.reconfigure(encoding='utf-8')
except AttributeError:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')
# ==============================================================================

# 配置 API Key
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("❌ 错误：未找到 API Key。")
    print("请确保目录下有一个 .env 文件，并且包含 OPENAI_API_KEY=sk-...")
    input("按回车键退出...")
    sys.exit()
client = OpenAI(api_key=api_key)


def select_language():
    """
    让用户选择输出提示词的语言
    """
    print("\n🌐 请选择生成的提示词语言 (Select Output Language):")
    print("1. English (推荐 - 适合 Sora, Runway, Midjourney)")
    print("2. 中文 (Chinese - 限制 500 字以内)")

    choice = input("请输入数字 [默认 1]: ").strip()

    if choice == "2":
        return "Chinese"
    else:
        return "English"


def generate_video_prompt(scene, subject, elements, camera_move, target_language="English"):
    """
    接收输入，根据 target_language 输出对应语言的高质量视频提示词
    """

    # --- 针对中文的特殊限制逻辑 ---
    limit_instruction = ""
    if target_language == "Chinese":
        # 如果是中文，强制添加字数限制指令
        limit_instruction = "CRITICAL CONSTRAINT: Strictly limit the output to **under 500 Chinese characters**. Within the limit, maximize the density of descriptive details."

    # 动态构建 System Prompt
    system_instruction = f"""
    You are an expert AI Video Prompt Engineer.

    Task:
    1. Analyze the user's input.
    2. Expand the concepts into a HIGH-FIDELITY video generation prompt.
    3. Ensure the output is in **{target_language}**.
    4. {limit_instruction}

    Expansion Guidelines:
    - **Visuals**: Add photorealistic textures, materials.
    - **Atmosphere**: Create a strong mood (ASMR, dreamcore, cinematic).
    - **Lighting**: Specify volumetric lighting, color palette.
    - **Camera**: Use professional camera terminology.

    **Output Format:** Output ONLY a single, refined paragraph in **{target_language}**. Do not include any other text.
    """

    user_content = f"""
    **User Input Requirements:**
    - Scene/Vibe: {scene}
    - Main Subject: {subject}
    - Elements: {elements}
    - Camera Movement: {camera_move}

    Generate the prompt in {target_language} now.
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_content}
            ],
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"API Error: {e}"


def main():
    print("\n--- 🎬 AI 视频提示词生成器 (多语言版+字数控制) ---")

    # 1. 第一步先选择语言
    target_lang = select_language()
    print(f"✅ 已选择输出语言: {target_lang}")
    if target_lang == "Chinese":
        print("   (已激活中文模式：细节最大化，字数限制 < 500)\n")
    else:
        print("   (已激活英文模式：不限字数，适合 Runway/Sora)\n")

    # 输入处理
    def get_input(prompt_text, default_value):
        try:
            user_input = input(f"{prompt_text} [默认: {default_value}]: ").strip()
            return user_input if user_input else default_value
        except UnicodeDecodeError:
            return default_value

    scene = get_input("1. 场景 (Scene)", "温暖木制海底舱室")
    subject = get_input("2. 主体 (Subject)", "床铺")
    elements = get_input("3. 元素 (Elements)", "观察玻璃窗，海龟，鲸鱼")
    camera_move = get_input("4. 运镜 (Camera)", "轻微向内移动")

    print("\n" + "-" * 40)
    print(f"正在处理: {scene} | 目标语言: {target_lang}...")
    print("AI 正在进行：语义理解 -> 细节扩充 -> 语言转译...")
    print("-" * 40 + "\n")

    # 2. 将选择的语言传给生成函数
    final_prompt = generate_video_prompt(scene, subject, elements, camera_move, target_lang)

    print(f"✅ **生成的视频提示词 ({target_lang}):**")
    print("=" * 40)
    print(final_prompt)
    print("=" * 40)
    print("\n完成。")


if __name__ == "__main__":
>>>>>>> 03fa8c3d40fd2c758f9a527a009fa481bf26cdaa
    main()