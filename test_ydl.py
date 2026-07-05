import yt_dlp

ydl_opts = {
    'format': 'bestaudio/best',
    'noplaylist': 'True',
    'quiet': True,
}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    info = ydl.extract_info("ytsearch:test", download=False)
    print(info['entries'][0].get('url', 'NO URL'))
