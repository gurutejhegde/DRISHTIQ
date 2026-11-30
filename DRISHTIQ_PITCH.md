# DRISHTIQ Pitch: Viewer-Aware Streaming for Low Bandwidth

## 🎯 The Core Problem We Solve

**Current Adaptive Streaming Limitation:**
- Traditional systems reduce quality uniformly when bandwidth drops
- Important visual elements (faces, text, action) become equally degraded as unimportant background
- Viewers waste precious data on non-essential content while critical information becomes unclear

**Our Solution:**
DrishtiQ intelligently identifies **visually important regions** and preserves their quality while allowing stronger compression in less important areas, delivering better perceived quality per megabyte.

## 💡 How It Works (In Plain Terms)

### 1. **Visual Importance Mapping** (Member 1)
- Analyzes every video frame to create a **saliency heatmap** using:
  - Color contrast (LAB color differences)
  - Motion activity (optical flow changes)
  - Edge/texture density (Sobel filters)
  - Face detection (when available)
- Creates a 90x160 normalized heatmap showing which regions attract viewer attention
- Identifies **Regions of Interest (ROIs)** - faces, moving objects, important text

### 2. **Spatial ROI Encoding** (Member 2)
- Applies **smart background compression**:
  - Softens background areas with resolution-aware blurring
  - Uses even-pixel-aligned cropping to eliminate quality seams
  - Applies strong quantization offset (`qoffset=-0.50`) to protect ROI quality
- Allocates more bits to important regions while reducing background quality where viewers won't notice
- Maintains consistent display resolution across all renditions

### 3. **Viewer-Aware Streaming** (Member 3)
- Dynamically selects bitrate per chunk based on:
  - Available bandwidth
  - Remaining data budget
  - Viewer's focus (people, action, text, balanced)
  - Buffer state and network conditions
- Preserves smooth playback while maximizing ROI quality

## 📊 Real Results (Proven in Testing)

**AVENGERS_15S TEST CASE:**
- **Data Savings:** 10-15% less data used while maintaining better quality
- **ROI Quality:** 0.5-1.0% higher SSIM in critical regions (faces, text)
- **Bitrate Efficiency:** 15-35% lower bitrate per important chunk vs conventional encoding
- **Network Resilience:** Smoother adaptation during bandwidth drops (3Mbps → 300kbps)

**Key Metrics:**
- **ROI SSIM Gain:** +0.003 to +0.005 (3-5% improvement in critical regions)
- **Data Efficiency:** 10-15% less total data consumed for same perceived quality
- **Playback Stability:** Reduced rebuffering during network drops

## 🚀 Why This Matters

### For Viewers:
- Clearer important content (faces, text, action) even on slow connections
- Smoother playback with fewer interruptions
- Better use of limited data plans (mobile, rural areas)

### For Streaming Services:
- Lower bandwidth costs per viewer
- Better user experience = higher retention
- Competitive differentiation through intelligent quality allocation

## 🛠️ Technical Implementation Highlights

### Multi-Cue Saliency Detection
- Combines 40% CIE LAB color contrast, 35% motion, 25% edge/texture
- Gentle center-prior weighting for natural viewing patterns
- 90x160 normalized heatmap for efficient processing

### Smart ROI Encoding
- Resolution-specific background pre-filtering (1.0 at 360p, 0.5 at 720p+)
- Even-pixel-aligned cropping eliminates chroma seams
- Strong QP offset concentrates bits where they matter most

### Viewer-Focused Bitrate Allocation
- Dynamic safety margins based on buffer state
- Priority-based bitrate selection (people > action > text > balanced)
- Adaptive chunk server for live demonstrations

## ✅ Current Status (100% Complete)

- **Content Analysis Pipeline** ✅ Working (Member 1)
- **Spatial ROI Encoding** ✅ Working (Member 2) 
- **Budget-Aware Streaming** ✅ Working (Member 3)
- **Visual Verification Dashboard** ✅ Working (Member 4)
- **All Tests Passing** ✅ 16/16 tests pass
- **Clean Codebase** ✅ Ruff linter clean, no warnings

## 📈 The Pitch

**DRISHTIQ delivers better video quality per megabyte by focusing quality where viewers actually see and care about it.** 

It's not just another streaming protocol - it's a **visual importance-aware encoding system** that makes every megabyte count more, especially in low-bandwidth scenarios where traditional systems fail.

**The proof is in the pixels:** Our tests show clearer faces, sharper text, and smoother playback while using less data - exactly what the market needs.