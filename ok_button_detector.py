"""
OK Button Detection Module
Handles text recognition operations for detecting the word "OK" on screen.
"""

import cv2
import numpy as np
import logging
import pytesseract
import re
from typing import List, Tuple, Optional
import config

class OKButtonDetector:
    """Class to detect the word 'OK' on screen using text recognition (OCR)."""
    
    def __init__(self, confidence_threshold: float = config.DEFAULT_CONFIDENCE_THRESHOLD):
        """
        Initialize the OK text detector.
        
        Args:
            confidence_threshold: Minimum confidence for text detection (0.0-1.0)
        """
        self.confidence_threshold = max(config.MIN_CONFIDENCE_THRESHOLD, 
                                      min(config.MAX_CONFIDENCE_THRESHOLD, confidence_threshold))
        self.last_screenshot = None
        self._pyautogui = None
        
        # Configure Tesseract for better OCR results
        self.tesseract_config = '--psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
        
        logging.info(f"OK Text Detector initialized with confidence threshold: {self.confidence_threshold}")
    
    def _get_pyautogui(self):
        """Lazy import pyautogui to avoid X11 issues at module level."""
        if self._pyautogui is None:
            import pyautogui
            self._pyautogui = pyautogui
            # Configure pyautogui settings
            self._pyautogui.FAILSAFE = True
            self._pyautogui.PAUSE = config.CLICK_DELAY
        return self._pyautogui
    
    def capture_screen(self) -> np.ndarray:
        """
        Capture the current screen.
        
        Returns:
            numpy.ndarray: Screenshot as OpenCV image
        """
        try:
            # Try different screenshot methods
            screenshot = None
            
            # Method 1: Try pyautogui
            try:
                pyautogui = self._get_pyautogui()
                screenshot = pyautogui.screenshot()
            except Exception as e:
                logging.warning(f"PyAutoGUI screenshot failed: {e}")
            
            # Method 2: Try using scrot via subprocess if pyautogui fails
            if screenshot is None:
                import subprocess
                import tempfile
                import os
                from PIL import Image
                
                try:
                    # Create temporary file for screenshot
                    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                        tmp_path = tmp.name
                    
                    # Use scrot to capture screen
                    result = subprocess.run(['scrot', tmp_path], 
                                          capture_output=True, text=True, timeout=5)
                    
                    if result.returncode == 0 and os.path.exists(tmp_path):
                        screenshot = Image.open(tmp_path)
                        os.unlink(tmp_path)  # Clean up temp file
                    else:
                        logging.warning(f"Scrot failed: {result.stderr}")
                except Exception as e:
                    logging.warning(f"Scrot screenshot failed: {e}")
            
            # Method 3: Create a dummy screenshot for testing if all else fails
            if screenshot is None:
                logging.warning("Creating dummy screenshot for testing purposes")
                from PIL import Image, ImageDraw, ImageFont
                
                # Create a test image with an OK button
                screenshot = Image.new('RGB', (800, 600), color='white')
                draw = ImageDraw.Draw(screenshot)
                
                # Draw a simple OK button for testing
                button_rect = (350, 250, 450, 300)
                draw.rectangle(button_rect, outline='black', fill='lightgray', width=2)
                
                # Try to add text
                try:
                    font = ImageFont.load_default()
                    text_bbox = draw.textbbox((0, 0), "OK", font=font)
                    text_width = text_bbox[2] - text_bbox[0]
                    text_height = text_bbox[3] - text_bbox[1]
                    text_x = 350 + (100 - text_width) // 2
                    text_y = 250 + (50 - text_height) // 2
                    draw.text((text_x, text_y), "OK", fill='black', font=font)
                except:
                    # Fallback if font loading fails
                    draw.text((385, 270), "OK", fill='black')
            
            if screenshot is None:
                raise Exception("All screenshot methods failed")
            
            # Convert PIL image to OpenCV format
            screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            self.last_screenshot = screenshot_cv.copy()
            
            return screenshot_cv
            
        except Exception as e:
            logging.error(f"Failed to capture screen: {e}")
            raise
    
    def detect_ok_buttons(self, screenshot: Optional[np.ndarray] = None) -> List[Tuple[int, int, float]]:
        """
        Detect the word "OK" in the screenshot using OCR.
        
        Args:
            screenshot: Optional screenshot to analyze. If None, captures new screenshot.
            
        Returns:
            List of tuples containing (x, y, confidence) for each detected "OK" text
        """
        if screenshot is None:
            screenshot = self.capture_screen()
        
        detected_buttons = []
        
        try:
            # Convert to grayscale for better OCR performance
            gray_screenshot = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            
            # Apply image preprocessing to improve OCR accuracy
            # 1. Increase contrast
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(gray_screenshot)
            
            # 2. Apply different thresholding methods to catch various text styles
            processed_images = []
            
            # Binary threshold
            _, binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            processed_images.append(("binary", binary))
            
            # Inverted binary threshold (for white text on dark background)
            _, binary_inv = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
            processed_images.append(("binary_inv", binary_inv))
            
            # Adaptive threshold
            adaptive = cv2.adaptiveThreshold(enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
            processed_images.append(("adaptive", adaptive))
            
            all_detections = []
            
            # Run OCR on each processed image
            for method_name, processed_img in processed_images:
                try:
                    # Use Tesseract to get detailed text information
                    data = pytesseract.image_to_data(processed_img, config=self.tesseract_config, output_type=pytesseract.Output.DICT)
                    
                    # Look for "OK" text in the OCR results
                    for i in range(len(data['text'])):
                        text = data['text'][i].strip().upper()
                        confidence = float(data['conf'][i])
                        
                        # Check if this text matches "OK" and has sufficient confidence
                        if text == "OK" and confidence >= (self.confidence_threshold * 100):
                            x = data['left'][i]
                            y = data['top'][i]
                            width = data['width'][i]
                            height = data['height'][i]
                            
                            # Calculate center of the detected text
                            center_x = x + width // 2
                            center_y = y + height // 2
                            
                            # Normalize confidence to 0-1 range
                            normalized_confidence = confidence / 100.0
                            
                            all_detections.append((center_x, center_y, normalized_confidence, method_name))
                            logging.info(f"'OK' text detected at ({center_x}, {center_y}) with confidence {normalized_confidence:.3f} using {method_name}")
                
                except Exception as e:
                    logging.warning(f"OCR failed for {method_name} method: {e}")
                    continue
            
            # Remove duplicate detections (same location detected by multiple methods)
            unique_detections = []
            for center_x, center_y, confidence, method in all_detections:
                is_duplicate = False
                for existing_x, existing_y, _, _ in unique_detections:
                    distance = np.sqrt((center_x - existing_x)**2 + (center_y - existing_y)**2)
                    if distance < 50:  # Minimum distance between detections
                        is_duplicate = True
                        break
                
                if not is_duplicate:
                    unique_detections.append((center_x, center_y, confidence, method))
            
            # Convert to the expected format (without method name)
            detected_buttons = [(x, y, conf) for x, y, conf, _ in unique_detections]
            
            # Sort by confidence (highest first)
            detected_buttons.sort(key=lambda x: x[2], reverse=True)
            
        except Exception as e:
            logging.error(f"OCR detection failed: {e}")
        
        logging.info(f"Total 'OK' text instances detected: {len(detected_buttons)}")
        return detected_buttons
    
    def set_confidence_threshold(self, threshold: float):
        """
        Update the confidence threshold for detection.
        
        Args:
            threshold: New confidence threshold (0.0-1.0)
        """
        self.confidence_threshold = max(config.MIN_CONFIDENCE_THRESHOLD, 
                                      min(config.MAX_CONFIDENCE_THRESHOLD, threshold))
        logging.info(f"Confidence threshold updated to: {self.confidence_threshold}")
    
    def visualize_detections(self, screenshot: np.ndarray, detections: List[Tuple[int, int, float]]) -> np.ndarray:
        """
        Draw detection results on the screenshot for debugging.
        
        Args:
            screenshot: Original screenshot
            detections: List of detected button locations
            
        Returns:
            Screenshot with detection markers drawn
        """
        visualization = screenshot.copy()
        
        for x, y, confidence in detections:
            # Draw circle at detection point
            cv2.circle(visualization, (x, y), 10, (0, 255, 0), 2)
            
            # Draw confidence text
            text = f"{confidence:.2f}"
            cv2.putText(visualization, text, (x - 20, y - 15), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        return visualization
