import { useEffect, useState } from 'react';

export default function CustomCursor() {
  const [position, setPosition] = useState({ x: 0, y: 0 });
  const [clicked, setClicked] = useState(false);
  const [hidden, setHidden] = useState(true);

  useEffect(() => {
    const addEventListeners = () => {
      document.addEventListener('mousemove', onMouseMove);
      document.addEventListener('mouseenter', onMouseEnter);
      document.addEventListener('mouseleave', onMouseLeave);
      document.addEventListener('mousedown', onMouseDown);
      document.addEventListener('mouseup', onMouseUp);
    };

    const removeEventListeners = () => {
      document.removeEventListener('mousemove', onMouseMove);
      document.removeEventListener('mouseenter', onMouseEnter);
      document.removeEventListener('mouseleave', onMouseLeave);
      document.removeEventListener('mousedown', onMouseDown);
      document.removeEventListener('mouseup', onMouseUp);
    };

    const onMouseMove = (e: MouseEvent) => {
      setPosition({ x: e.clientX, y: e.clientY });
      setHidden(false);
    };

    const onMouseLeave = () => {
      setHidden(true);
    };

    const onMouseEnter = () => {
      setHidden(false);
    };

    const onMouseDown = () => {
      setClicked(true);
    };

    const onMouseUp = () => {
      setClicked(false);
    };

    addEventListeners();
    return () => removeEventListeners();
  }, []);

  if (typeof navigator !== 'undefined' && navigator.maxTouchPoints > 0) {
    return null; // Don't show custom cursor on touch devices
  }

  return (
    <>
      <div 
        className={`fixed top-0 left-0 w-8 h-8 rounded-full border border-primary/50 mix-blend-screen pointer-events-none z-[100] transition-transform duration-100 ease-out flex items-center justify-center -translate-x-1/2 -translate-y-1/2 ${hidden ? 'opacity-0' : 'opacity-100'} ${clicked ? 'scale-75 bg-primary/20' : 'scale-100'}`}
        style={{ transform: `translate(${position.x}px, ${position.y}px) translate(-50%, -50%)` }}
      />
      <div 
        className={`fixed top-0 left-0 w-1.5 h-1.5 bg-primary rounded-full mix-blend-screen pointer-events-none z-[100] transition-opacity duration-300 -translate-x-1/2 -translate-y-1/2 ${hidden ? 'opacity-0' : 'opacity-100'}`}
        style={{ transform: `translate(${position.x}px, ${position.y}px) translate(-50%, -50%)` }}
      />
      <div 
        className={`fixed top-0 left-0 w-64 h-64 bg-primary/10 rounded-full blur-[64px] mix-blend-screen pointer-events-none z-[0] transition-opacity duration-500 -translate-x-1/2 -translate-y-1/2 ${hidden ? 'opacity-0' : 'opacity-100'}`}
        style={{ transform: `translate(${position.x}px, ${position.y}px) translate(-50%, -50%)` }}
      />
      <style>{`
        body, a, button, input, select, textarea {
          cursor: none !important;
        }
      `}</style>
    </>
  );
}
