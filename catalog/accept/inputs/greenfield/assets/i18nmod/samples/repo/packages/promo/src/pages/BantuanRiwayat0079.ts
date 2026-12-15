// promo/pages/BantuanRiwayat0079.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanRiwayat0079(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.empty.notice', { amount: fmtRp(total) }));
  lines.push(t ('promo.list.label'));
  lines.push(t('promo.form.caption'));
  lines.push("pakai t('promo.summary.subtitle') untuk teks");
  lines.push(t('promo.detail.note', { amount: fmtRp(total) }));
  lines.push("pakai t('promo.detail.hint') untuk teks");
  return lines;
}

