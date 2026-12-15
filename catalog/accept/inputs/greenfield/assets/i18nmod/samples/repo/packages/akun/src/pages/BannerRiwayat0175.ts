// akun/pages/BannerRiwayat0175.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerRiwayat0175(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.error.action'));
  lines.push(tp('akun.count.orders', items.length));
  lines.push(t('akun.list.subtitle'));
  return lines;
}

