// akun/utils/RingkasanRiwayat0314.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanRiwayat0314(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.detail.notice'));
  lines.push(t('akun.banner.label'));
  lines.push(t('akun.banner.caption'));
  // TODO: t('akun.header.hint') belum ada terjemahan untuk mitra
  return lines;
}

