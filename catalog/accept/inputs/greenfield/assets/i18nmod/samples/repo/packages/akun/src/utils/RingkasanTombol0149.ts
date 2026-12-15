// akun/utils/RingkasanTombol0149.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTombol0149(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.subtitle'));
  lines.push(t('akun.form.subtitle'));
  lines.push(t('akun.dialog.caption'));
  lines.push(t("akun.detail.caption"));
  return lines;
}

