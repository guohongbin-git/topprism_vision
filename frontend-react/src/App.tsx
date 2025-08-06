import React, { useState } from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import Container from '@mui/material/Container';
import Typography from '@mui/material/Typography';
import Grid from '@mui/material/Grid';
import Box from '@mui/material/Box';
import CircularProgress from '@mui/material/CircularProgress';
import Alert from '@mui/material/Alert';
import axios from 'axios';

import Layout from './components/Layout';
import FeatureCard from './components/FeatureCard';
import ImageUploader from './components/ImageUploader';
import ResultDisplay from './components/ResultDisplay';

// 导入图标
import FingerprintIcon from '@mui/icons-material/Fingerprint';
import CameraIcon from '@mui/icons-material/Camera';
import StorefrontIcon from '@mui/icons-material/Storefront';
import PolicyIcon from '@mui/icons-material/Policy';

// --- 主题配置 (与之前相同) ---
const darkTheme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#00AEEF',
    },
    background: {
      default: '#05070E',
      paper: 'rgba(15, 22, 36, 0.6)',
    },
    text: {
      primary: '#E6E6E6',
      secondary: '#B3B3B3',
    }
  },
  typography: {
    fontFamily: '"Inter", "Roboto", "Helvetica", "Arial", sans-serif',
    h2: { fontWeight: 700 },
    h6: { fontWeight: 400 }
  }
});

// --- 功能列表 (与之前相同) ---
const features = [
  { icon: <FingerprintIcon />, title: 'EXIF信息检测', description: '提取并解析图像的元数据，揭示设备、位置和拍摄参数。', endpoint: 'exif' },
  { icon: <CameraIcon />, title: '翻拍检测', description: '通过频域分析，检测摩尔纹和像素网格等屏幕翻拍的特征。', endpoint: 'recapturing' },
  { icon: <StorefrontIcon />, title: '门店招牌检测', description: '利用LLM识别并提取图像中的门店招牌信息，并进行综合分析。', endpoint: 'shopsign' },
  { icon: <PolicyIcon />, title: '门店匹配', description: '利用GPS和POI信息进行店铺匹配。', endpoint: 'shop-match' }
];

// --- API基础URL ---
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000/api/detect';

function App() {
  // --- 状态管理 ---
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [apiResult, setApiResult] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileSelect = (file: File) => {
    setSelectedFile(file);
    setApiResult(null); // 新图片上传后清空旧结果
    setError(null);
  };

  const handleCardClick = async (endpoint: string) => {
    if (!selectedFile) {
      setError("请先上传一张图片。");
      return;
    }
    if (endpoint.includes('即将推出')) {
        setError("该功能即将推出，敬请期待！");
        return;
    }

    setIsLoading(true);
    setError(null);
    setApiResult(null);

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await axios.post(`${API_BASE_URL}/${endpoint}`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        timeout: 60000, // 60秒超时
      });
      setApiResult(response.data);
    } catch (err: any) {
      if (axios.isAxiosError(err) && err.response) {
        setError(`API错误: ${err.response.status} - ${JSON.stringify(err.response.data)}`);
      } else {
        setError(`请求失败: ${err.message}`);
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <ThemeProvider theme={darkTheme}>
      <CssBaseline />
      <Layout>
        <Box sx={{ height: '100vh', overflowY: 'auto' }}>
          <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
            <Typography variant="h2" component="h1" gutterBottom align="center" sx={{ mb: 2 }}>
              Topprism Vision
            </Typography>
            <Typography variant="h6" component="h2" gutterBottom align="center" color="text.secondary" sx={{ mb: 6 }}>
              一个先进的图像取证与分析平台
            </Typography>

            <Grid container spacing={5}>
              {/* 左侧：上传和结果 */}
              <Grid item xs={12} md={5}>
                <Box sx={{ position: 'sticky', top: 32 }}>
                  <Box sx={{ mb: 4 }}>
                    <ImageUploader onFileSelect={handleFileSelect} />
                  </Box>
                  {isLoading && (
                    <Box sx={{ display: 'flex', justifyContent: 'center', my: 4 }}>
                      <CircularProgress />
                    </Box>
                  )}
                  {error && (
                    <Alert severity="error" sx={{ mt: 2 }}>{error}</Alert>
                  )}
                  {apiResult && (
                    <ResultDisplay data={apiResult} />
                  )}
                </Box>
              </Grid>

              {/* 右侧：功能卡片 */}
              <Grid item xs={12} md={7}>
                <Grid container spacing={3}>
                  {features.map((feature) => (
                    <Grid item xs={12} sm={6} key={feature.endpoint}>
                      <FeatureCard
                        icon={feature.icon}
                        title={feature.title}
                        description={feature.description}
                        onClick={() => handleCardClick(feature.endpoint.includes('即将推出') ? '即将推出' : feature.endpoint)}
                      />
                    </Grid>
                  ))}
                  {/* 添加一些额外的卡片来测试滚动 */}
                  {features.map((feature) => (
                    <Grid item xs={12} sm={6} key={`${feature.endpoint}-2`}>
                      <FeatureCard
                        icon={feature.icon}
                        title={`${feature.title} (副本)`}
                        description={feature.description}
                        onClick={() => handleCardClick(feature.endpoint.includes('即将推出') ? '即将推出' : feature.endpoint)}
                      />
                    </Grid>
                  ))}
                </Grid>
              </Grid>
            </Grid>
          </Container>
        </Box>
      </Layout>
    </ThemeProvider>
  );
}

export default App;
