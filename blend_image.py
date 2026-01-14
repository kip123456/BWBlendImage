from PIL import Image
import numpy as np

def resize_and_center(img, size):
    """
    将图片按指定尺寸居中裁剪或填充。
    :param img: 输入图像。
    :param size: 目标尺寸 (width, height)。
    :return: 调整后的图像。
    """
    img.thumbnail(size)
    new_img = Image.new("L", size)

    paste_x = (size[0] - img.width) // 2
    paste_y = (size[1] - img.height) // 2
    
    new_img.paste(img, (paste_x, paste_y))
    
    return new_img

def adjust_gray_range(img, old_min, old_max, new_min, new_max):
    """
    调整灰度范围。
    :param img: 输入图像。
    :param old_min: 原始最小值。
    :param old_max: 原始最大值。
    :param new_min: 新最小值。
    :param new_max: 新最大值。
    :return: 调整后的图像。
    """
    # Convert to numpy array for easier manipulation
    np_img = np.array(img, dtype=np.float32)
    
    # Normalize to [0, 1]
    np_img = (np_img - old_min) / (old_max - old_min)
    
    # Scale to desired range
    np_img = np_img * (new_max - new_min) + new_min
    
    # Clip values outside the desired range and convert back to uint8
    np_img = np.clip(np_img, new_min, new_max)
    np_img = np_img.astype(np.uint8)
    
    return Image.fromarray(np_img)

def blend_images_custom(img1_path, img2_path, output_path, blend_func):
    """
    使用用户提供的混合函数融合两张图片。
    :param img1_path: 第一张图片路径（白背景下显示）。
    :param img2_path: 第二张图片路径（黑背景下显示）。
    :param output_path: 输出图片路径。
    :param blend_func: 用户提供的混合函数。
    """
    img1 = Image.open(img1_path).convert("L")
    img2 = Image.open(img2_path).convert("L")

    # Determine the largest size and resize/center both images
    max_size = (max(img1.width, img2.width), max(img1.height, img2.height))
    img1 = resize_and_center(img1, max_size)
    img2 = resize_and_center(img2, max_size)


    # Adjust gray ranges
    img1 = adjust_gray_range(img1, 0, 255, 150, 222)  # White background image
    img2 = adjust_gray_range(img2, 0, 255, 30, 100)    # Black background image

    # Apply custom blend function
    result_img = blend_func(img1, img2)

    # Save the result
    result_img.save(output_path)

# Example blend function
def example_blend_func(img1, img2):
    np_img1 = np.array(img1, dtype=np.float32)
    np_img2 = np.array(img2, dtype=np.float32)
  
            
    alpha = np.zeros_like(np_img1, dtype=np.uint8)
    gray = np.zeros_like(alpha)
    h,w = np_img1.shape
    for i in range(0,h):
        for j in range(0,w):
            b = np_img2[i,j]/255
            d = np_img1[i,j]/255
            a = d - b 
            c = b/(1-d+b)
            alpha[i,j] = int(a*255)
            gray[i,j] = int(c*255)
    rgba = np.stack([gray, gray, gray, alpha], axis=-1)  # (H, W, 4)
    return Image.fromarray(rgba, mode='RGBA')

# 使用函数
blend_images_custom('white.webp', 'black.webp', 'blended_image.png', example_blend_func)