/* ISI block-transform translation of the public rfactordec.c algorithm; see
 * isi_crypt.py for the project attribution and the Python oracle. */
#include <stddef.h>
#include <stdint.h>

static uint8_t stream_byte(int enctype, uint64_t key, unsigned int position) {
    static const unsigned int table0[8] = {0, 40, 24, 8, 32, 56, 16, 48};
    static const unsigned int table1[8] = {56, 32, 48, 16, 40, 0, 8, 24};
    unsigned int shift;
    if (enctype == 0) {
        shift = table0[position & 7U];
    } else {
        shift = table1[key & 7U];
    }
    return (uint8_t)((((UINT64_C(0x000000ff000000ff) << shift) & key) >> shift) & 0xffU);
}

int isi_crypt_transform(uint8_t *data, size_t size, int enctype, uint64_t key,
                        int encrypt, size_t skip) {
    size_t block_size;
    size_t length;
    size_t remainder;
    size_t x;
    size_t i;
    size_t block;
    uint64_t t = 0;
    unsigned int mask = 1;
    unsigned int nblocks = 0;

    if (enctype == 0) {
        block_size = 64;
    } else if (enctype == 1) {
        block_size = 128;
    } else {
        return 1;
    }
    if (skip > size || (size != 0 && data == NULL)) {
        return 2;
    }
    length = size - skip;
    remainder = length % block_size;
    x = skip;

    for (i = 0; i < remainder; ++i) {
        uint8_t c = data[x];
        uint8_t out = (uint8_t)(stream_byte(enctype, key, (unsigned int)(i & 7U)) ^ c);
        data[x] = out;
        if (encrypt) {
            c = out;
        }
        t |= ((uint64_t)(c & mask)) << (i & 63U);
        ++x;
    }

    for (block = 0; block < length / block_size; ++block) {
        key ^= t;
        t = 0;
        ++nblocks;
        mask = 1U << (nblocks & 7U);
        for (i = 0; i < block_size; ++i) {
            uint8_t c = data[x];
            uint8_t out = (uint8_t)(stream_byte(
                enctype, key, (unsigned int)((remainder + i) & 7U)) ^ c);
            data[x] = out;
            if (encrypt) {
                c = out;
            }
            t |= ((uint64_t)(c & mask)) << (i & 63U);
            ++x;
        }
    }
    return 0;
}
