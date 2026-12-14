// toko/components/BannerFilter0240.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerFilter0240(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('toko.empty.caption') belum ada terjemahan untuk mitra
  lines.push("pakai t('toko.header.help') untuk teks");
  lines.push(t('toko.banner.note'));
  lines.push(t('toko.detail.cta'));
  // TODO: t('toko.summary.note') belum ada terjemahan untuk mitra
  lines.push(t('toko.header.subtitle'));
  lines.push(t('toko.form.note'));
  return lines;
}

