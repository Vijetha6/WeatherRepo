import hashlib

keys=[
    'c80e213b2807190025be63729d4f37c5',
    '2468091c220d4c2f0cb962565cb0e392',
    'ecc81847d139f9e0c9f4ee5b66b0f331',
    'd2381a61cf998f280046e1a068629d31',
    'a40248c82e1edf4dc67bef00294d46b0',
    'd0d9fb00f8f542bf117e6386bbdab167'
]

for k in keys:
    shift=sum(ord(c) for c in k[:4])%256
    hand=hashlib.md5(f"{k}{shift}".encode()).hexdigest()
    print(k, hand)