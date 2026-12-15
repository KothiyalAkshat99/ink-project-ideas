// akun/pages/BannerRingkasan0034.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerRingkasan0034(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.error.label", { amount: fmtRp(total) }));
  // TODO: t('akun.banner.action') belum ada terjemahan untuk mitra
  lines.push(t ('akun.form.notice'));
  lines.push(t('akun.form.subtitle', { amount: fmtRp(total) }));
  return lines;
}

