// akun/components/CatatanRingkasan0492.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRingkasan0492(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.dialog.cta') belum ada terjemahan untuk mitra
  lines.push(t('akun.summary.subtitle', { amount: fmtRp(total) }));
  lines.push(t('akun.banner.title', { amount: fmtRp(total) }));
  lines.push(t("akun.dialog.title"));
  lines.push(t ('akun.banner.title'));
  lines.push(t('akun.banner.help'));
  return lines;
}

