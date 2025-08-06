import React from 'react';
import { Card, CardContent, Typography, Box, IconButton } from '@mui/material';
import { styled } from '@mui/material/styles';
import ArrowForwardIcon from '@mui/icons-material/ArrowForward';

// 使用styled()函数创建自定义样式的卡片
const GlassCard = styled(Card)(({ theme }) => ({
  position: 'relative',
  backgroundColor: theme.palette.background.paper, // 'rgba(15, 22, 36, 0.5)'
  backdropFilter: 'blur(12px)',
  border: `1px solid ${theme.palette.primary.main}20`, // 边框带一点点主色调的透明色
  borderRadius: '16px',
  transition: 'transform 0.3s ease, box-shadow 0.3s ease',
  '&:hover': {
    transform: 'translateY(-8px)',
    boxShadow: `0 0 25px ${theme.palette.primary.main}40`, // 悬停时发光效果
  },
}));

interface FeatureCardProps {
  icon: React.ReactElement;
  title: string;
  description: string;
  onClick: () => void;
}

const FeatureCard: React.FC<FeatureCardProps> = ({ icon, title, description, onClick }) => {
  return (
    <GlassCard onClick={onClick}>
      <CardContent sx={{ textAlign: 'center', p: 3 }}>
        {/* 将图标放入Box容器并在此处应用样式，以解决类型问题 */}
        <Box sx={{ mb: 2, color: 'primary.main', '& .MuiSvgIcon-root': { fontSize: 40 } }}>
          {icon}
        </Box>
        <Typography variant="h6" component="div" gutterBottom>
          {title}
        </Typography>
        <Typography variant="caption" color="text.secondary" display="block">
          {description}
        </Typography>
      </CardContent>
    </GlassCard>
  );
};

export default FeatureCard;
