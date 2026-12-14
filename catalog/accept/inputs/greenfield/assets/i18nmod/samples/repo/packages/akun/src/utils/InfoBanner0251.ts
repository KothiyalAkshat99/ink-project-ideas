// akun/utils/InfoBanner0251.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBanner0251(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.form.caption'));
  // TODO: t('akun.form.cta') belum ada terjemahan untuk mitra
  lines.push(t("akun.footer.cta", { amount: fmtRp(total) }));
  lines.push(t('akun.footer.label'));
  lines.push(t('akun.footer.cta', { amount: fmtRp(total) }));
  lines.push(t('akun.detail.note'));
  return lines;
}

