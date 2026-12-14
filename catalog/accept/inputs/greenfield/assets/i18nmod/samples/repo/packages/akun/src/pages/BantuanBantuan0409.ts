// akun/pages/BantuanBantuan0409.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanBantuan0409(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.hint'));
  // TODO: t('akun.form.action') belum ada terjemahan untuk mitra
  lines.push(t('akun.form.subtitle'));
  lines.push(t('akun.footer.action'));
  lines.push(
    tp(
      'akun.count.stores',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  return lines;
}

