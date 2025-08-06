import React from 'react';
import {
  Box, Typography, Paper, styled, List, ListItem, ListItemIcon,
  ListItemText, Divider, Chip, Accordion, AccordionSummary, AccordionDetails
} from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';

// --- Icons for different data points ---
import PhoneIphoneIcon from '@mui/icons-material/PhoneIphone';
import CameraRollIcon from '@mui/icons-material/CameraRoll';
import EventIcon from '@mui/icons-material/Event';
import GpsFixedIcon from '@mui/icons-material/GpsFixed';
import CheckCircleOutlineIcon from '@mui/icons-material/CheckCircleOutline';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';
import HelpOutlineIcon from '@mui/icons-material/HelpOutline';
import InsightsIcon from '@mui/icons-material/Insights';
import StorefrontIcon from '@mui/icons-material/Storefront'; // Added for shopsign
import TextFieldsIcon from '@mui/icons-material/TextFields'; // Added for shopsign
import StyleIcon from '@mui/icons-material/Style'; // Added for shopsign
import ErrorOutlineIcon from '@mui/icons-material/ErrorOutline'; // Added for shopsign

const StyledPaper = styled(Paper)(({ theme }) => ({
  padding: theme.spacing(2),
  backgroundColor: 'rgba(15, 22, 36, 0.7)', // 增加一点不透明度
  backdropFilter: 'blur(12px)',
  border: `1px solid ${theme.palette.primary.main}20`,
  borderRadius: '16px',
  marginTop: theme.spacing(4),
}));

// --- Helper component for Key-Value pairs ---
const InfoItem: React.FC<{ icon: React.ReactElement; primary: string; secondary: string | number }> = ({ icon, primary, secondary }) => (
  <ListItem>
    <ListItemIcon sx={{ color: 'primary.main' }}>{icon}</ListItemIcon>
    <ListItemText primary={primary} secondary={String(secondary)} />
  </ListItem>
);

// --- Renderer for EXIF Data ---
const ExifResult: React.FC<{ data: any }> = ({ data }) => {
  const gps = data.GPS信息;
  return (
    <List dense>
      <InfoItem icon={<PhoneIphoneIcon />} primary="设备品牌" secondary={data.设备品牌} />
      <Divider component="li" variant="inset" />
      <InfoItem icon={<CameraRollIcon />} primary="设备型号" secondary={data.设备型号} />
      <Divider component="li" variant="inset" />
      <InfoItem icon={<EventIcon />} primary="拍摄日期" secondary={data.拍摄日期} />
      {gps && (
        <>
          <Divider component="li" variant="inset" />
          <InfoItem icon={<GpsFixedIcon />} primary="GPS坐标" secondary={`${gps.纬度.toFixed(6)}, ${gps.经度.toFixed(6)}`} />
        </>
      )}
    </List>
  );
};

// --- Renderer for Recapturing Data ---
const RecapturingResult: React.FC<{ data: any }> = ({ data }) => (
  <List dense>
    <ListItem>
      <ListItemIcon>
        {data.recaptured ? <WarningAmberIcon color="error" /> : <CheckCircleOutlineIcon color="success" />}
      </ListItemIcon>
      <ListItemText primary="是否为翻拍" />
      <Chip
        label={data.recaptured ? "是" : "否"}
        color={data.recaptured ? "error" : "success"}
        size="small"
      />
    </ListItem>
    <Divider component="li" variant="inset" />
    <InfoItem icon={<InsightsIcon />} primary="置信度" secondary={`${(data.confidence * 100).toFixed(1)}%`} />
    <Divider component="li" variant="inset" />
    <InfoItem icon={<HelpOutlineIcon />} primary="分析原因" secondary={data.reason} />
  </List>
);

// --- Renderer for ShopSign Data ---
const ShopSignResult: React.FC<{ data: any }> = ({ data }) => (
  <List dense>
    <ListItem>
      <ListItemIcon>
        {data.shop_sign_detected ? <CheckCircleOutlineIcon color="success" /> : <WarningAmberIcon color="error" />}
      </ListItemIcon>
      <ListItemText primary="门店招牌检测" />
      <Chip
        label={data.shop_sign_detected ? "已检测到" : "未检测到"}
        color={data.shop_sign_detected ? "success" : "error"}
        size="small"
      />
    </ListItem>
    {data.shop_sign_detected && data.llm_analysis && (
      <>
        <Divider component="li" variant="inset" />
        <InfoItem icon={<CheckCircleOutlineIcon />} primary="招牌清晰可读" secondary={data.llm_analysis.is_clear_readable ? "是" : "否"} />
        <Divider component="li" variant="inset" />
        <InfoItem icon={<TextFieldsIcon />} primary="主要信息" secondary={data.llm_analysis.main_info} />
        <Divider component="li" variant="inset" />
        <InfoItem icon={<StyleIcon />} primary="风格类型" secondary={data.llm_analysis.style_type} />
        <Divider component="li" variant="inset" />
        <InfoItem icon={<ErrorOutlineIcon />} primary="是否存在异常" secondary={data.llm_analysis.is_abnormal ? "是" : "否"} />
        <Divider component="li" variant="inset" />
        <InfoItem icon={<InsightsIcon />} primary="综合状态" secondary={data.llm_analysis.overall_status} />
        <Divider component="li" variant="inset" />
        <InfoItem icon={<HelpOutlineIcon />} primary="分析依据" secondary={data.llm_analysis.reasoning} />
      </>
    )}
    {!data.shop_sign_detected && data.reason && (
      <>
        <Divider component="li" variant="inset" />
        <InfoItem icon={<HelpOutlineIcon />} primary="未检测到原因" secondary={data.reason} />
      </>
    )}
  </List>
);

interface ResultDisplayProps {
  data: any;
}

const ResultDisplay: React.FC<ResultDisplayProps> = ({ data }) => {
  let resultType = null;
  let resultData = null;

  if (data?.exif_data) {
    resultType = 'exif';
    resultData = data.exif_data;
  } else if (data?.analysis_result) {
    // Distinguish between recapturing and shopsign based on internal fields
    if (data.analysis_result.hasOwnProperty('recaptured')) {
      resultType = 'recapturing';
      resultData = data.analysis_result;
    } else if (data.analysis_result.hasOwnProperty('shop_sign_detected')) {
      resultType = 'shopsign';
      resultData = data.analysis_result;
    }
  }

  return (
    <StyledPaper>
      <Typography variant="h6" sx={{ mb: 1, pl: 2 }}>
        分析结果
      </Typography>
      
      {resultType === 'exif' && <ExifResult data={resultData} />}
      {resultType === 'recapturing' && <RecapturingResult data={resultData} />}
      {resultType === 'shopsign' && <ShopSignResult data={resultData} />}
      {!resultType && <Typography sx={{p: 2}}>无法识别的返回格式。</Typography>}

      {/* 可折叠的原始JSON数据 */}
      <Accordion sx={{ background: 'transparent', boxShadow: 'none', mt: 1 }}>
        <AccordionSummary expandIcon={<ExpandMoreIcon />}>
          <Typography variant="caption" color="text.secondary">查看原始JSON</Typography>
        </AccordionSummary>
        <AccordionDetails>
          <Paper sx={{ p: 2, backgroundColor: 'rgba(0,0,0,0.3)', maxHeight: '200px', overflowY: 'auto' }}>
            <pre style={{ whiteSpace: 'pre-wrap', wordBreak: 'break-all', fontSize: '0.75rem', margin: 0 }}>
              {JSON.stringify(data, null, 2)}
            </pre>
          </Paper>
        </AccordionDetails>
      </Accordion>
    </StyledPaper>
  );
};

export default ResultDisplay;