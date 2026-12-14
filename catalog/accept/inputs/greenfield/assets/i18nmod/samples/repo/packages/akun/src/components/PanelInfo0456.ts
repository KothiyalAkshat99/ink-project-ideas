// akun/components/PanelInfo0456.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelInfo0456(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.error.hint', { amount: fmtRp(total) }));
  // TODO: t('akun.error.cta') belum ada terjemahan untuk mitra
  lines.push(t("akun.list.hint"));
  lines.push(t('akun.form.subtitle'));
  lines.push(t('akun.footer.caption'));
  lines.push(t('akun.form.action', { amount: fmtRp(total) }));
  return lines;
}

