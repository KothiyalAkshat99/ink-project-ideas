// promo/components/RingkasanRiwayat0426.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanRiwayat0426(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.header.help') belum ada terjemahan untuk mitra
  lines.push(t ('promo.dialog.title'));
  lines.push(t('promo.form.hint'));
  lines.push(t('promo.error.subtitle'));
  lines.push(t('promo.summary.title'));
  lines.push(t("promo.summary.notice"));
  return lines;
}

