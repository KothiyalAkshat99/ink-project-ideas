// akun/pages/MenuTombol0319.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuTombol0319(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.list.caption"));
  lines.push(tracker.t('klik'));
  // TODO: t('akun.summary.cta') belum ada terjemahan untuk mitra
  lines.push(t("akun.error.cta"));
  lines.push(t('akun.footer.notice'));
  lines.push(t('akun.form.note'));
  lines.push(t('akun.footer.notice'));
  return lines;
}

