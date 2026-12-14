// pencarian/components/BannerDaftar0291.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDaftar0291(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pencarian.empty.label') untuk teks");
  lines.push(t('pencarian.form.label', { amount: fmtRp(total) }));
  lines.push(t('pencarian.detail.caption'));
  lines.push(t('pencarian.detail.notice'));
  return lines;
}

