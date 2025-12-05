import hashlib
import uuid


def gen_64bit_uuid(signed: bool = True) -> int:
    """生成64位UUID，这是将128位UUID通过SHA-1哈希后取前8字节（64位），是一个有损压缩的过程，理论上会有碰撞风险，但实际使用中碰撞概率极低，可以忽略不计"""
    # 使用SHA-1哈希后取前8字节（64位）
    hash_bytes = hashlib.sha1(uuid.uuid4().bytes).digest()[:8]
    # 转换为整数
    return int.from_bytes(hash_bytes, byteorder='big', signed=signed)
