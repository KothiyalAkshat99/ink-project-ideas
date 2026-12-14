// ulasan/components/BannerBantuan0240.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerBantuan0240(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.note'));
  lines.push(t("ulasan.form.subtitle"));
  // TODO: t('ulasan.form.title') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.form.subtitle'));
  lines.push(t('ulasan.list.label'));
  lines.push(t("ulasan.form.label"));
  return lines;
}

