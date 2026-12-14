// promo/pages/DaftarKartu0196.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKartu0196(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.banner.help'));
  lines.push(t('promo.form.note'));
  lines.push(t('promo.detail.notice'));
  lines.push("pakai t('promo.detail.notice') untuk teks");
  // TODO: t('promo.summary.caption') belum ada terjemahan untuk mitra
  return lines;
}

