from setuptools import setup, find_packages

setup(
    name="natural-text-to-speech",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        'pyttsx3==2.90',
        'gTTS==2.3.2',
    ],
    entry_points={
        'console_scripts': [
            'text-to-speech=text_to_speech:main',
        ],
    },
    author="Your Name",
    author_email="your.email@example.com",
    description="A natural text-to-speech application with emotion detection",
    long_description=open('README.md').read(),
    long_description_content_type="text/markdown",
    keywords="text-to-speech, emotion, speech synthesis",
    url="https://github.com/yourusername/text-to-speech",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
    ],
    python_requires='>=3.7',
) 