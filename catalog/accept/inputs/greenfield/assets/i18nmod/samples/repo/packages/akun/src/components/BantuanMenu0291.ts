// akun/components/BantuanMenu0291.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanMenu0291(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.empty.notice"));
  // TODO: t('akun.empty.hint') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t("akun.footer.action"));
  // TODO: t('akun.error.help') belum ada terjemahan untuk mitra
  lines.push(t('akun.header.caption', { amount: fmtRp(total) }));
  return lines;
}

