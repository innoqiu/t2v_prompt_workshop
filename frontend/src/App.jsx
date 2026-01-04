import React, { useState } from 'react';
import axios from 'axios';
import { Camera, Image as ImageIcon, Type, RefreshCw, Check, Copy, Wand2 } from 'lucide-react';

// API 地址 (根据你后端运行地址调整)
const API_BASE = "http://127.0.0.1:8000/api";

function App() {
  const [mode, setMode] = useState('text'); // 'text' | 'image'

  // --- 文本模式状态 ---
  const [textForm, setTextForm] = useState({
    scene: '', subject: '', elements: '', camera: '', language: 'English'
  });
  const [textResult, setTextResult] = useState('');
  const [loading, setLoading] = useState(false);

  // --- 图片模式状态 ---
  const [imageStep, setImageStep] = useState(1); // 1:Upload, 2:Review, 3:Camera, 4:Result
  const [selectedFile, setSelectedFile] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [imageDescription, setImageDescription] = useState('');
  // eslint-disable-next-line no-unused-vars
  const [selectedCamera, setSelectedCamera] = useState('');
  const [finalImagePrompt, setFinalImagePrompt] = useState('');

  // ================= 文本模式逻辑 =================
  const handleTextSubmit = async () => {
    if (!textForm.scene) return alert("请至少输入场景描述");
    setLoading(true);
    try {
      const res = await axios.post(`${API_BASE}/generate-text`, {
        scene: textForm.scene,
        subject: textForm.subject,
        elements: textForm.elements,
        camera_move: textForm.camera,
        language: textForm.language
      });
      setTextResult(res.data.result);
    } catch (err) {
      console.error(err);
      alert("生成失败，请检查后端是否启动: " + (err.response?.data?.detail || err.message));
    }
    setLoading(false);
  };

  // ================= 图片模式逻辑 =================
  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      setImagePreview(URL.createObjectURL(file));
      // 重置后续步骤
      setImageStep(1);
      setImageDescription('');
      setFinalImagePrompt('');
    }
  };

  const analyzeImage = async () => {
    if (!selectedFile) return alert("请先选择图片");
    setLoading(true);
    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const res = await axios.post(`${API_BASE}/analyze-image`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setImageDescription(res.data.description);
      setImageStep(2); // 进入检查阶段
    } catch (err) {
      console.error(err);
      alert("分析失败: " + (err.response?.data?.detail || err.message));
    }
    setLoading(false);
  };

  const handleCameraSelect = async (camId) => {
    setSelectedCamera(camId);
    setLoading(true);
    // 立即生成最终结果
    try {
      const res = await axios.post(`${API_BASE}/finalize-prompt`, {
        description: imageDescription,
        camera_option_id: camId
      });
      setFinalImagePrompt(res.data.final_prompt);
      setImageStep(4); // 进入最终结果页
    } catch (err) {
      alert("拼接失败");
    }
    setLoading(false);
  };

  // ================= 样式对象 (Inline Styles) =================
  // 为了方便你直接使用，这里使用了内联样式。实际项目中建议使用 CSS Modules 或 Tailwind

  const containerStyle = {
    maxWidth: '900px', margin: '40px auto', padding: '30px', fontFamily: '"Inter", system-ui, sans-serif',
    backgroundColor: '#ffffff', borderRadius: '16px', boxShadow: '0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1)',
    color: '#1f2937'
  };

  const headerStyle = {
    textAlign: 'center', marginBottom: '40px'
  };

  const labelStyle = {
    display: 'block', fontWeight: '600', marginBottom: '8px', color: '#374151', fontSize: '14px'
  };

  const inputStyle = {
    width: '100%', padding: '12px 16px', marginBottom: '20px', borderRadius: '8px',
    border: '1px solid #d1d5db', fontSize: '15px', outline: 'none', transition: 'border-color 0.2s',
    boxSizing: 'border-box' // 关键：防止 padding 撑大宽度
  };

  const btnStyle = {
    backgroundColor: '#2563eb', color: 'white', padding: '12px 24px', borderRadius: '8px',
    border: 'none', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px',
    fontSize: '15px', fontWeight: '500', transition: 'background 0.2s',
    opacity: loading ? 0.7 : 1, pointerEvents: loading ? 'none' : 'auto'
  };

  const tabBtnStyle = (active) => ({
    flex: 1, padding: '14px', border: 'none', cursor: 'pointer',
    backgroundColor: active ? '#2563eb' : '#f3f4f6',
    color: active ? 'white' : '#4b5563',
    fontWeight: '600', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px',
    borderRadius: '8px', transition: 'all 0.2s'
  });

  return (
    <div style={{minHeight: '100vh', backgroundColor: '#f3f4f6', padding: '20px'}}>
      <div style={containerStyle}>

        {/* 标题区 */}
        <div style={headerStyle}>
          <h1 style={{fontSize: '28px', fontWeight: '800', color: '#111827', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '12px'}}>
            <Wand2 size={32} color="#2563eb"/> AI 视频提示词工坊
          </h1>
          <p style={{color: '#6b7280', marginTop: '8px'}}>从灵感到专业的 Sora / Runway 提示词，只需几秒钟。</p>
        </div>

        {/* 模式切换 Tabs */}
        <div style={{display: 'flex', gap: '10px', marginBottom: '30px', padding: '5px', backgroundColor: '#f9fafb', borderRadius: '10px', border: '1px solid #e5e7eb'}}>
          <button onClick={() => setMode('text')} style={tabBtnStyle(mode === 'text')}>
            <Type size={18} /> 文本构想模式
          </button>
          <button onClick={() => setMode('image')} style={tabBtnStyle(mode === 'image')}>
            <ImageIcon size={18} /> 图片拓展模式
          </button>
        </div>

        {/* ============== 文本模式内容 ============== */}
        {mode === 'text' && (
          <div style={{animation: 'fadeIn 0.3s ease'}}>
            <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px'}}>
              <div>
                <label style={labelStyle}>1. 场景/氛围 (Scene)</label>
                <input style={inputStyle} placeholder="例如: 温暖木制海底舱室, 赛博朋克街道..." value={textForm.scene} onChange={e => setTextForm({...textForm, scene: e.target.value})} />
              </div>
              <div>
                 <label style={labelStyle}>2. 主体 (Subject)</label>
                 <input style={inputStyle} placeholder="例如: 床铺, 穿着雨衣的女孩..." value={textForm.subject} onChange={e => setTextForm({...textForm, subject: e.target.value})} />
              </div>
            </div>

            <label style={labelStyle}>3. 期望元素 (Elements)</label>
            <input style={inputStyle} placeholder="例如: 鲸鱼，海龟，霓虹灯牌..." value={textForm.elements} onChange={e => setTextForm({...textForm, elements: e.target.value})} />

            <div style={{display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '20px'}}>
              <div>
                <label style={labelStyle}>4. 镜头移动 (Camera)</label>
                <input style={inputStyle} placeholder="例如: 缓慢推进 (Slow Dolly In)..." value={textForm.camera} onChange={e => setTextForm({...textForm, camera: e.target.value})} />
              </div>
              <div>
                <label style={labelStyle}>5. 语言 (Language)</label>
                <select style={inputStyle} value={textForm.language} onChange={e => setTextForm({...textForm, language: e.target.value})}>
                  <option value="English">English (Sora/Runway)</option>
                  <option value="Chinese">中文 (阅读用)</option>
                </select>
              </div>
            </div>

            <button onClick={handleTextSubmit} disabled={loading} style={{...btnStyle, width: '100%', justifyContent: 'center', marginTop: '10px'}}>
              {loading ? 'AI 正在疯狂思考中...' : '✨ 生成提示词'}
            </button>

            {textResult && (
              <div style={{marginTop: '30px', padding: '20px', backgroundColor: '#eff6ff', borderRadius: '12px', border: '1px solid #bfdbfe', position: 'relative'}}>
                <h3 style={{margin: '0 0 15px 0', color: '#1e40af', display: 'flex', alignItems: 'center', gap: '8px', fontSize: '16px'}}>
                  <Check size={18}/> 生成结果
                </h3>
                <p style={{whiteSpace: 'pre-wrap', color: '#1e3a8a', lineHeight: '1.6', fontSize: '15px'}}>{textResult}</p>
                <button
                  onClick={() => {navigator.clipboard.writeText(textResult); alert("已复制！")}}
                  style={{position: 'absolute', top: '15px', right: '15px', padding: '8px 12px', border: '1px solid #bfdbfe', borderRadius: '6px', background: 'white', cursor: 'pointer', color: '#2563eb', fontSize: '12px', display: 'flex', gap: '5px', alignItems: 'center'}}
                >
                  <Copy size={14}/> 复制
                </button>
              </div>
            )}
          </div>
        )}

        {/* ============== 图片模式内容 ============== */}
        {mode === 'image' && (
          <div style={{animation: 'fadeIn 0.3s ease'}}>

            {/* Step 1: 上传 */}
            {imageStep === 1 && (
              <div style={{textAlign: 'center', padding: '60px 40px', border: '2px dashed #e5e7eb', borderRadius: '12px', backgroundColor: '#f9fafb'}}>
                <div style={{marginBottom: '20px'}}>
                  {imagePreview ? (
                    <img src={imagePreview} alt="Preview" style={{maxHeight: '300px', maxWidth: '100%', borderRadius: '8px', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.1)'}} />
                  ) : (
                    <div style={{width: '80px', height: '80px', background: '#e5e7eb', borderRadius: '50%', margin: '0 auto', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                      <ImageIcon size={40} color="#9ca3af"/>
                    </div>
                  )}
                </div>

                <input
                  type="file"
                  id="fileInput"
                  onChange={handleFileChange}
                  accept="image/*"
                  style={{display: 'none'}}
                />
                <label htmlFor="fileInput" style={{...btnStyle, display: 'inline-flex', margin: '0 auto 15px auto', backgroundColor: 'white', color: '#374151', border: '1px solid #d1d5db', boxShadow: '0 1px 2px rgba(0,0,0,0.05)'}}>
                  {selectedFile ? '更换图片' : '选择一张参考图'}
                </label>

                {selectedFile && (
                  <div style={{marginTop: '20px'}}>
                    <button onClick={analyzeImage} disabled={loading} style={{...btnStyle, margin: '0 auto', width: '200px', justifyContent: 'center'}}>
                      {loading ? '正在分析画面...' : '🚀 开始分析'}
                    </button>
                  </div>
                )}
              </div>
            )}

            {/* Step 2: 确认描述 */}
            {imageStep === 2 && (
              <div>
                <h3 style={{display: 'flex', alignItems: 'center', gap: '10px', fontSize: '18px', marginBottom: '15px'}}>
                  <span style={{background: '#d1fae5', color: '#047857', width: '28px', height: '28px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '14px'}}>1</span>
                  确认 AI 对图片的理解
                </h3>
                <textarea
                  value={imageDescription}
                  onChange={(e) => setImageDescription(e.target.value)}
                  style={{...inputStyle, height: '180px', fontFamily: 'monospace', lineHeight: '1.5', resize: 'vertical'}}
                />
                <div style={{display: 'flex', gap: '15px'}}>
                  <button onClick={analyzeImage} style={{...btnStyle, backgroundColor: 'white', color: '#ef4444', border: '1px solid #fee2e2'}}>
                    <RefreshCw size={16}/> 重试 / 重新生成
                  </button>
                  <button onClick={() => setImageStep(3)} style={{...btnStyle, flex: 1, justifyContent: 'center', backgroundColor: '#10b981'}}>
                    <Check size={18}/> 描述准确，下一步
                  </button>
                </div>
              </div>
            )}

            {/* Step 3: 选择运镜 */}
            {imageStep === 3 && (
              <div>
                 <h3 style={{display: 'flex', alignItems: 'center', gap: '10px', fontSize: '18px', marginBottom: '15px'}}>
                  <span style={{background: '#dbeafe', color: '#1d4ed8', width: '28px', height: '28px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '14px'}}>2</span>
                  选择运镜方式 (Camera Movement)
                </h3>
                <div style={{display: 'grid', gap: '15px', marginTop: '15px'}}>
                  {[
                    {id: 'pan_right', title: '👉 水平摇摄 (Pan Right)', desc: '镜头平缓向右移动，适合展示环境全貌。'},
                    {id: 'dolly_in', title: '🔍 缓慢推进 (Dolly In)', desc: '产生沉浸感，引导视线聚焦主体，非常适合开场。'},
                    {id: 'static_focus', title: '🧊 固定镜头 (Static Focus)', desc: '完全静止，强调光影变化和微小的动态细节（如尘埃、呼吸）。'}
                  ].map(opt => (
                    <div key={opt.id}
                      onClick={() => handleCameraSelect(opt.id)}
                      style={{
                        padding: '20px', border: '2px solid transparent', borderRadius: '12px', cursor: 'pointer',
                        backgroundColor: '#f9fafb', transition: 'all 0.2s',
                        borderColor: selectedCamera === opt.id ? '#2563eb' : 'transparent',
                        boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
                      }}
                      onMouseOver={e => {e.currentTarget.style.backgroundColor = '#eff6ff'; e.currentTarget.style.borderColor = '#bfdbfe'}}
                      onMouseOut={e => {e.currentTarget.style.backgroundColor = '#f9fafb'; e.currentTarget.style.borderColor = 'transparent'}}
                    >
                      <div style={{fontWeight: '700', marginBottom: '6px', color: '#1f2937', fontSize: '16px'}}>{opt.title}</div>
                      <div style={{fontSize: '14px', color: '#6b7280'}}>{opt.desc}</div>
                    </div>
                  ))}
                </div>
                {loading && <p style={{textAlign: 'center', color: '#6b7280', marginTop: '20px'}}>正在拼接最终提示词...</p>}
              </div>
            )}

            {/* Step 4: 最终结果 */}
            {imageStep === 4 && (
              <div style={{textAlign: 'center', animation: 'fadeIn 0.5s ease'}}>
                <div style={{width: '60px', height: '60px', background: '#dcfce7', borderRadius: '50%', margin: '0 auto 20px auto', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                  <Check size={32} color="#166534"/>
                </div>
                <h3 style={{color: '#166534', fontSize: '22px', marginBottom: '20px'}}>最终提示词生成完毕!</h3>

                <div style={{padding: '25px', backgroundColor: '#f0fdf4', borderRadius: '12px', border: '1px solid #bbf7d0', textAlign: 'left', whiteSpace: 'pre-wrap', marginBottom: '30px', color: '#14532d', lineHeight: '1.6', boxShadow: 'inset 0 2px 4px rgba(0,0,0,0.05)'}}>
                  {finalImagePrompt}
                </div>

                <div style={{display: 'flex', gap: '15px', justifyContent: 'center'}}>
                   <button onClick={() => {navigator.clipboard.writeText(finalImagePrompt); alert("已复制！")}} style={{...btnStyle, padding: '12px 30px', fontSize: '16px'}}>
                    <Copy size={18}/> 一键复制
                  </button>
                  <button onClick={() => {setImageStep(1); setSelectedFile(null); setImagePreview(null);}} style={{...btnStyle, backgroundColor: 'white', color: '#4b5563', border: '1px solid #d1d5db'}}>
                    <RefreshCw size={18}/> 新的创作
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;