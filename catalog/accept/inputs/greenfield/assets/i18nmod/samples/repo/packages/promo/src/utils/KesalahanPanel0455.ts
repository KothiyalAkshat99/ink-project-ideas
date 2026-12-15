// promo/utils/KesalahanPanel0455.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanPanel0455(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.detail.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('promo.form.notice'));
  lines.push(t('promo.list.note'));
  lines.push(t('promo.dialog.hint'));
  lines.push(t('promo.detail.notice'));
  lines.push(t("promo.header.help"));
  lines.push("pakai t('promo.detail.cta') untuk teks");
  return lines;
}

