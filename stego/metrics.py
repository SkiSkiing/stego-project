"""Christian: quality and capacity measurements."""


def psnr_between(original_path, modified_path):
    """PSNR in dB between two images. Hint: skimage.metrics.peak_signal_noise_ratio."""
    raise NotImplementedError("TODO Christian")


def ssim_between(original_path, modified_path):
    """SSIM (0 to 1) between two images. Hint: skimage.metrics.structural_similarity, channel_axis=2."""
    raise NotImplementedError("TODO Christian")


def video_quality(original_frames_dir, modified_frames_dir):
    """Average PSNR and SSIM over frames. Return (avg_psnr, avg_ssim)."""
    raise NotImplementedError("TODO Christian")
