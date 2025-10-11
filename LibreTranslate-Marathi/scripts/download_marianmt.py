from huggingface_hub import snapshot_download
snapshot_download(repo_id='Helsinki-NLP/opus-mt-en-mr', local_dir='./models/en-mr-marianmt')
print('Downloaded MarianMT model to ./models/en-mr-marianmt')
