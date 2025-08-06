import React from 'react';
import { Box, GlobalStyles } from '@mui/material';

const backgroundStyles = (
  <GlobalStyles
    styles={(theme) => ({
      'body': {
        '--gradient-color-1': '#3399FF',
        '--gradient-color-2': '#9444D4',
        '--gradient-color-3': '#44D494',
        '--gradient-color-4': '#D44444',
        'background': theme.palette.background.default,
      },
      '.background-container': {
        'position': 'fixed',
        'top': 0,
        'left': 0,
        'width': '100%',
        'height': '100%',
        'zIndex': -1,
        'overflow': 'hidden',
      },
      '.background-container::before, .background-container::after': {
        'content': '""',
        'position': 'absolute',
        'top': '50%',
        'left': '50%',
        'width': '100vmax', // 使用vmax确保覆盖整个视口
        'height': '100vmax',
        'borderRadius': '50%',
        'animation': 'move 20s linear infinite',
        'filter': 'blur(150px)', // 增加模糊度
      },
      '.background-container::before': {
        'background': 'radial-gradient(circle at center, var(--gradient-color-1), var(--gradient-color-2))',
        'transform': 'translate(-70%, -30%)',
      },
      '.background-container::after': {
        'background': 'radial-gradient(circle at center, var(--gradient-color-3), var(--gradient-color-4))',
        'transform': 'translate(70%, 30%)',
        'animationDelay': '-10s',
      },
      '@keyframes move': {
        '0%, 100%': {
          transform: 'translate(0%, 0%) rotate(0deg)',
        },
        '25%': {
          transform: 'translate(10%, -10%) rotate(90deg)',
        },
        '50%': {
          transform: 'translate(-10%, 10%) rotate(180deg)',
        },
        '75%': {
          transform: 'translate(5%, 5%) rotate(270deg)',
        },
      },
    })}
  />
);

interface LayoutProps {
  children: React.ReactNode;
}

const Layout: React.FC<LayoutProps> = ({ children }) => {
  return (
    <>
      {backgroundStyles}
      <div className="background-container" />
      <Box sx={{ position: 'relative', zIndex: 1 }}>
        {children}
      </Box>
    </>
  );
};

export default Layout;
