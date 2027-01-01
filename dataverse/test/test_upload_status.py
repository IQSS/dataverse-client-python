import pytest
import requests

from dataverse.dataset import Dataset
from dataverse.exceptions import OperationFailedError


class Container(object):
    class connection(object):
        auth = None


@pytest.mark.parametrize('status', [301, 403, 413, 500, 200, 201, 204])
def test_upload_status(monkeypatch, status):
    dataset = Dataset(title='Example', dataverse=Container(),
                      edit_media_uri='https://example.org/files')
    refreshed = []

    def post(url, **kwargs):
        assert url == dataset.edit_media_uri
        response = requests.Response()
        response.status_code = status
        return response

    monkeypatch.setattr(requests, 'post', post)
    monkeypatch.setattr(dataset, 'get_metadata',
                        lambda refresh=False: refreshed.append(refresh))

    if status >= 300:
        with pytest.raises(OperationFailedError) as exc:
            dataset.upload_file('data.csv', b'x,y')
        assert str(status) in str(exc.value)
        assert refreshed == []
    else:
        dataset.upload_file('data.csv', b'x,y')
        assert refreshed == [True]
