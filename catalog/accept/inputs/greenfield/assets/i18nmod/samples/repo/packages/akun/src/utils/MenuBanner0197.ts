// akun/utils/MenuBanner0197.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuBanner0197(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.note', { amount: fmtRp(total) }));
  // TODO: t('akun.detail.notice') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t("akun.footer.title"));
  // TODO: t('akun.footer.cta') belum ada terjemahan untuk mitra
  return lines;
}

